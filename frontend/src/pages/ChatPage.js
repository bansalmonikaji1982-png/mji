import { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useTheme } from '../contexts/ThemeContext';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';
import { toast } from 'sonner';
import Sidebar from '../components/chat/Sidebar';
import ChatHeader from '../components/chat/ChatHeader';
import MessageList from '../components/chat/MessageList';
import Composer from '../components/chat/Composer';
import EmptyState from '../components/chat/EmptyState';
import SolutionPicker from '../components/chat/SolutionPicker';
import ImageGenerator from '../components/chat/ImageGenerator';
import { Sheet, SheetContent } from '../components/ui/sheet';
import { Button } from '../components/ui/button';
import { Menu } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function ChatPage() {
  const { user, token, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  
  const [conversations, setConversations] = useState([]);
  const [activeConversation, setActiveConversation] = useState(null);
  const [messages, setMessages] = useState([]);
  const [models, setModels] = useState([]);
  const [solutions, setSolutions] = useState({ chat: [], code: [], marketing: [], image: [] });
  const [selectedModel, setSelectedModel] = useState('balanced');
  const [selectedSolution, setSelectedSolution] = useState('chat');
  const [isStreaming, setIsStreaming] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [loadingConversations, setLoadingConversations] = useState(true);
  const [userCredits, setUserCredits] = useState(50);
  const [userPlan, setUserPlan] = useState('free');
  const [showSolutionPicker, setShowSolutionPicker] = useState(false);
  
  const abortControllerRef = useRef(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    const fetchModels = async () => {
      try {
        const response = await axios.get(`${API}/models`);
        setModels(response.data.models);
      } catch (error) {
        console.error('Failed to fetch models:', error);
      }
    };
    fetchModels();
  }, []);
  
  useEffect(() => {
    const fetchSolutions = async () => {
      try {
        const response = await axios.get(`${API}/solutions`);
        setSolutions(response.data);
      } catch (error) {
        console.error('Failed to fetch solutions:', error);
      }
    };
    fetchSolutions();
  }, []);
  
  useEffect(() => {
    const fetchSubscription = async () => {
      if (!token) return;
      try {
        const response = await axios.get(`${API}/user/subscription`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        setUserCredits(response.data.credits);
        setUserPlan(response.data.plan);
      } catch (error) {
        console.error('Failed to fetch subscription:', error);
      }
    };
    fetchSubscription();
  }, [token]);

  const fetchConversations = useCallback(async () => {
    try {
      const response = await axios.get(`${API}/conversations`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setConversations(response.data);
    } catch (error) {
      console.error('Failed to fetch conversations:', error);
    } finally {
      setLoadingConversations(false);
    }
  }, [token]);

  useEffect(() => {
    if (token) {
      fetchConversations();
    }
  }, [token, fetchConversations]);

  const loadConversation = async (conversationId) => {
    try {
      const response = await axios.get(`${API}/conversations/${conversationId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setMessages(response.data.messages);
      setActiveConversation(response.data.conversation);
      if (response.data.conversation.model_key) {
        setSelectedModel(response.data.conversation.model_key);
      }
      if (response.data.conversation.solution_type) {
        setSelectedSolution(response.data.conversation.solution_type);
      }
    } catch (error) {
      console.error('Failed to load conversation:', error);
      toast.error('Failed to load conversation');
    }
  };

  const createNewChat = async (solutionType = 'chat') => {
    setActiveConversation(null);
    setMessages([]);
    setSelectedSolution(solutionType);
    setSidebarOpen(false);
    setShowSolutionPicker(false);
  };

  const deleteConversation = async (conversationId) => {
    try {
      await axios.delete(`${API}/conversations/${conversationId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setConversations(prev => prev.filter(c => c.id !== conversationId));
      if (activeConversation?.id === conversationId) {
        setActiveConversation(null);
        setMessages([]);
      }
      toast.success('Conversation deleted');
    } catch (error) {
      toast.error('Failed to delete conversation');
    }
  };

  const renameConversation = async (conversationId, newTitle) => {
    try {
      await axios.patch(`${API}/conversations/${conversationId}`, 
        { title: newTitle },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setConversations(prev => prev.map(c => 
        c.id === conversationId ? { ...c, title: newTitle } : c
      ));
      if (activeConversation?.id === conversationId) {
        setActiveConversation(prev => ({ ...prev, title: newTitle }));
      }
    } catch (error) {
      toast.error('Failed to rename conversation');
    }
  };

  const sendMessage = async (content, attachments = []) => {
    if (!content.trim() || isStreaming) return;

    if (userCredits <= 0 && userCredits !== -1) {
      toast.error('No credits remaining. Please upgrade your plan.');
      navigate('/pricing');
      return;
    }

    setIsStreaming(true);
    
    const tempUserMsg = {
      id: 'temp-user-' + Date.now(),
      role: 'user',
      content,
      attachments,
      created_at: new Date().toISOString()
    };
    setMessages(prev => [...prev, tempUserMsg]);

    const tempAssistantMsg = {
      id: 'temp-assistant-' + Date.now(),
      role: 'assistant',
      content: '',
      model_key: selectedModel,
      solution_type: selectedSolution,
      isStreaming: true,
      created_at: new Date().toISOString()
    };
    setMessages(prev => [...prev, tempAssistantMsg]);

    try {
      abortControllerRef.current = new AbortController();
      
      const response = await fetch(`${API}/chat/send`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          conversation_id: activeConversation?.id || null,
          model_key: selectedModel,
          solution_type: selectedSolution,
          message: content,
          attachments: attachments.map(a => a.id)
        }),
        signal: abortControllerRef.current.signal
      });

      if (response.status === 402) {
        toast.error('Insufficient credits. Please upgrade your plan.');
        setMessages(prev => prev.filter(m => m.id !== tempUserMsg.id && m.id !== tempAssistantMsg.id));
        navigate('/pricing');
        return;
      }

      if (!response.ok) {
        throw new Error('Failed to send message');
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let fullContent = '';
      let conversationId = activeConversation?.id;
      let assistantMsgId = null;
      let userMsgId = null;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6);
            if (dataStr === '[DONE]') continue;

            try {
              const data = JSON.parse(dataStr);
              
              if (data.type === 'meta') {
                conversationId = data.conversation_id || conversationId;
                assistantMsgId = data.message_id;
                userMsgId = data.user_message_id;
                
                if (!activeConversation && conversationId) {
                  fetchConversations();
                  setActiveConversation({ id: conversationId, title: content.slice(0, 50), solution_type: selectedSolution });
                }
                continue;
              }

              if (data.error) {
                toast.error(data.error);
                continue;
              }

              if (data.choices && data.choices[0]?.delta?.content) {
                fullContent += data.choices[0].delta.content;
                setMessages(prev => prev.map(msg => 
                  msg.id === tempAssistantMsg.id || msg.id === assistantMsgId
                    ? { ...msg, content: fullContent, id: assistantMsgId || msg.id }
                    : msg
                ));
              }
            } catch (e) {}
          }
        }
      }

      setMessages(prev => prev.map(msg => {
        if (msg.id === tempUserMsg.id && userMsgId) return { ...msg, id: userMsgId };
        if ((msg.id === tempAssistantMsg.id || msg.id === assistantMsgId) && assistantMsgId) {
          return { ...msg, id: assistantMsgId, isStreaming: false, content: fullContent };
        }
        return msg;
      }));

      // Update credits
      if (userCredits > 0) {
        setUserCredits(prev => prev - 1);
      }
      fetchConversations();

    } catch (error) {
      if (error.name !== 'AbortError') {
        toast.error('Failed to send message');
        setMessages(prev => prev.filter(m => m.id !== tempUserMsg.id && m.id !== tempAssistantMsg.id));
      }
    } finally {
      setIsStreaming(false);
      abortControllerRef.current = null;
    }
  };

  const regenerateResponse = async () => {
    if (!activeConversation || isStreaming) return;
    setIsStreaming(true);

    const lastAssistantIdx = [...messages].reverse().findIndex(m => m.role === 'assistant');
    if (lastAssistantIdx === -1) return;
    
    const actualIdx = messages.length - 1 - lastAssistantIdx;
    const messagesWithoutLast = messages.slice(0, actualIdx);
    
    const tempAssistantMsg = {
      id: 'temp-assistant-' + Date.now(),
      role: 'assistant',
      content: '',
      model_key: selectedModel,
      isStreaming: true,
      created_at: new Date().toISOString()
    };
    setMessages([...messagesWithoutLast, tempAssistantMsg]);

    try {
      abortControllerRef.current = new AbortController();
      
      const response = await fetch(`${API}/chat/regenerate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          conversation_id: activeConversation.id,
          model_key: selectedModel
        }),
        signal: abortControllerRef.current.signal
      });

      if (!response.ok) throw new Error('Failed to regenerate');

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let fullContent = '';
      let assistantMsgId = null;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6);
            if (dataStr === '[DONE]') continue;

            try {
              const data = JSON.parse(dataStr);
              if (data.type === 'meta') {
                assistantMsgId = data.message_id;
                continue;
              }
              if (data.choices && data.choices[0]?.delta?.content) {
                fullContent += data.choices[0].delta.content;
                setMessages(prev => prev.map(msg => 
                  msg.id === tempAssistantMsg.id || msg.id === assistantMsgId
                    ? { ...msg, content: fullContent, id: assistantMsgId || msg.id }
                    : msg
                ));
              }
            } catch (e) {}
          }
        }
      }

      setMessages(prev => prev.map(msg => 
        (msg.id === tempAssistantMsg.id || msg.id === assistantMsgId) && assistantMsgId
          ? { ...msg, id: assistantMsgId, isStreaming: false, content: fullContent }
          : msg
      ));

    } catch (error) {
      if (error.name !== 'AbortError') {
        toast.error('Failed to regenerate response');
      }
    } finally {
      setIsStreaming(false);
      abortControllerRef.current = null;
    }
  };

  const stopStreaming = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
  };

  const generateImage = async (prompt) => {
    if (!prompt.trim() || isStreaming) return;

    if (userCredits <= 0 && userCredits !== -1) {
      toast.error('No credits remaining. Please upgrade your plan.');
      navigate('/pricing');
      return;
    }

    setIsStreaming(true);
    
    try {
      const response = await axios.post(
        `${API}/chat/generate-image`,
        {
          prompt,
          conversation_id: activeConversation?.id || null,
          model_key: selectedModel,
          solution_type: 'image_generate'
        },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      if (response.data.success) {
        // Add user message
        const userMsg = {
          id: response.data.user_message_id,
          role: 'user',
          content: prompt,
          created_at: new Date().toISOString()
        };
        
        // Add assistant message with image
        const assistantMsg = {
          id: response.data.message_id,
          role: 'assistant',
          content: response.data.text || 'Image generated successfully',
          image_data: response.data.image_data,
          created_at: new Date().toISOString()
        };
        
        setMessages(prev => [...prev, userMsg, assistantMsg]);
        
        if (!activeConversation) {
          setActiveConversation({ id: response.data.conversation_id, title: prompt.slice(0, 50) });
          fetchConversations();
        }
        
        // Update credits
        if (userCredits > 0) {
          setUserCredits(prev => prev - 1);
        }
        
        toast.success('Image generated successfully!');
      }
    } catch (error) {
      console.error('Image generation error:', error);
      if (error.response?.status === 402) {
        toast.error('Insufficient credits. Please upgrade your plan.');
        navigate('/pricing');
      } else {
        toast.error(error.response?.data?.detail || 'Failed to generate image');
      }
    } finally {
      setIsStreaming(false);
    }
  };

  const exportConversation = async (format = 'pdf') => {
    if (!activeConversation) {
      toast.error('No conversation to export');
      return;
    }

    try {
      const response = await axios.get(
        `${API}/conversations/${activeConversation.id}/export?format=${format}`,
        {
          headers: { Authorization: `Bearer ${token}` },
          responseType: 'blob'
        }
      );

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${activeConversation.title || 'conversation'}.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      toast.success(`Conversation exported as ${format.toUpperCase()}`);
    } catch (error) {
      console.error('Export error:', error);
      toast.error('Failed to export conversation');
    }
  };



  const sidebarContent = (
    <Sidebar
      conversations={conversations}
      activeConversation={activeConversation}
      onSelectConversation={(conv) => {
        loadConversation(conv.id);
        setSidebarOpen(false);
      }}
      onNewChat={() => setShowSolutionPicker(true)}
      onDeleteConversation={deleteConversation}
      onRenameConversation={renameConversation}
      user={user}
      userCredits={userCredits}
      userPlan={userPlan}
      onLogout={logout}
      onNavigateToPricing={() => navigate('/pricing')}
      loading={loadingConversations}
      solutions={solutions}
    />
  );

  return (
    <div className="flex h-screen bg-background relative">
      <div className="bg-pattern" />
      <div className="gradient-subtle absolute inset-0 pointer-events-none" />
      
      <div className="hidden md:block w-80 flex-shrink-0 relative z-10">
        {sidebarContent}
      </div>

      <Sheet open={sidebarOpen} onOpenChange={setSidebarOpen}>
        <SheetContent side="left" className="p-0 w-80">
          {sidebarContent}
        </SheetContent>
      </Sheet>

      <motion.div 
        className="flex-1 flex flex-col min-w-0 relative z-10"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.3 }}
      >
        <ChatHeader
          models={models}
          selectedModel={selectedModel}
          onModelChange={setSelectedModel}
          solutions={solutions}
          selectedSolution={selectedSolution}
          onSolutionChange={setSelectedSolution}
          theme={theme}
          onThemeToggle={toggleTheme}
          user={user}
          userCredits={userCredits}
          userPlan={userPlan}
          onLogout={logout}
          onNavigateToPricing={() => navigate('/pricing')}
          onExport={exportConversation}
          hasActiveConversation={!!activeConversation}
          mobileMenuButton={
            <Button variant="ghost" size="icon" className="md:hidden" onClick={() => setSidebarOpen(true)}>
              <Menu className="h-5 w-5" />
            </Button>
          }
        />

        <div className="flex-1 overflow-y-auto">
          {selectedSolution === 'image_generate' && messages.length === 0 ? (
            <ImageGenerator 
              onGenerate={generateImage}
              isGenerating={isStreaming}
            />
          ) : messages.length === 0 ? (
            <EmptyState 
              selectedModel={selectedModel} 
              models={models}
              selectedSolution={selectedSolution}
              solutions={solutions}
              onSolutionChange={(sol) => {
                setSelectedSolution(sol);
                setShowSolutionPicker(false);
              }}
            />
          ) : (
            <MessageList
              messages={messages}
              models={models}
              onCopyMessage={(content) => {
                navigator.clipboard.writeText(content);
                toast.success('Copied to clipboard');
              }}
              onRegenerateResponse={regenerateResponse}
              isStreaming={isStreaming}
            />
          )}
          <div ref={messagesEndRef} />
        </div>

        {selectedSolution === 'image_generate' ? null : (
          <Composer
            onSendMessage={sendMessage}
            onStopStreaming={stopStreaming}
            isStreaming={isStreaming}
            token={token}
            selectedSolution={selectedSolution}
          />
        )}
      </motion.div>

      {/* Solution Picker Modal */}
      <AnimatePresence>
        {showSolutionPicker && (
          <SolutionPicker
            solutions={solutions}
            onSelect={(sol) => createNewChat(sol)}
            onClose={() => setShowSolutionPicker(false)}
          />
        )}
      </AnimatePresence>
    </div>
  );
}
