import { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useTheme } from '../contexts/ThemeContext';
import { motion } from 'framer-motion';
import axios from 'axios';
import { toast } from 'sonner';
import Sidebar from '../components/chat/Sidebar';
import ChatHeader from '../components/chat/ChatHeader';
import MessageList from '../components/chat/MessageList';
import Composer from '../components/chat/Composer';
import EmptyState from '../components/chat/EmptyState';
import { Sheet, SheetContent, SheetTrigger } from '../components/ui/sheet';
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
  const [selectedModel, setSelectedModel] = useState('balanced');
  const [isStreaming, setIsStreaming] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [loadingConversations, setLoadingConversations] = useState(true);
  const [userCredits, setUserCredits] = useState(50);
  
  const abortControllerRef = useRef(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Fetch models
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
  
  // Fetch user subscription/credits
  useEffect(() => {
    const fetchSubscription = async () => {
      if (!token) return;
      try {
        const response = await axios.get(`${API}/user/subscription`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        setUserCredits(response.data.credits);
      } catch (error) {
        console.error('Failed to fetch subscription:', error);
      }
    };
    fetchSubscription();
  }, [token]);

  // Fetch conversations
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

  // Fetch conversation messages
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
    } catch (error) {
      console.error('Failed to load conversation:', error);
      toast.error('Failed to load conversation');
    }
  };

  // Create new conversation
  const createNewChat = async () => {
    setActiveConversation(null);
    setMessages([]);
    setSidebarOpen(false);
  };

  // Delete conversation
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
      console.error('Failed to delete conversation:', error);
      toast.error('Failed to delete conversation');
    }
  };

  // Rename conversation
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
      toast.success('Conversation renamed');
    } catch (error) {
      console.error('Failed to rename conversation:', error);
      toast.error('Failed to rename conversation');
    }
  };

  // Send message
  const sendMessage = async (content, attachments = []) => {
    if (!content.trim() || isStreaming) return;

    setIsStreaming(true);
    
    // Optimistically add user message
    const tempUserMsg = {
      id: 'temp-user-' + Date.now(),
      role: 'user',
      content,
      attachments,
      created_at: new Date().toISOString()
    };
    setMessages(prev => [...prev, tempUserMsg]);

    // Add placeholder for assistant message
    const tempAssistantMsg = {
      id: 'temp-assistant-' + Date.now(),
      role: 'assistant',
      content: '',
      model_key: selectedModel,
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
          message: content,
          attachments: attachments.map(a => a.id)
        }),
        signal: abortControllerRef.current.signal
      });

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
              
              // Handle metadata
              if (data.type === 'meta') {
                conversationId = data.conversation_id || conversationId;
                assistantMsgId = data.message_id;
                userMsgId = data.user_message_id;
                
                // Update conversation list if new
                if (!activeConversation && conversationId) {
                  fetchConversations();
                  setActiveConversation({ id: conversationId, title: content.slice(0, 50) });
                }
                continue;
              }

              // Handle error
              if (data.error) {
                toast.error(data.error);
                continue;
              }

              // Handle content chunk
              if (data.choices && data.choices[0]?.delta?.content) {
                const content = data.choices[0].delta.content;
                fullContent += content;
                
                setMessages(prev => prev.map(msg => 
                  msg.id === tempAssistantMsg.id || msg.id === assistantMsgId
                    ? { ...msg, content: fullContent, id: assistantMsgId || msg.id }
                    : msg
                ));
              }
            } catch (e) {
              // Ignore parse errors
            }
          }
        }
      }

      // Finalize messages
      setMessages(prev => prev.map(msg => {
        if (msg.id === tempUserMsg.id && userMsgId) {
          return { ...msg, id: userMsgId };
        }
        if ((msg.id === tempAssistantMsg.id || msg.id === assistantMsgId) && assistantMsgId) {
          return { ...msg, id: assistantMsgId, isStreaming: false, content: fullContent };
        }
        return msg;
      }));

      // Refresh conversations to update titles
      fetchConversations();

    } catch (error) {
      if (error.name !== 'AbortError') {
        console.error('Send message error:', error);
        toast.error('Failed to send message');
        // Remove temp messages on error
        setMessages(prev => prev.filter(m => 
          m.id !== tempUserMsg.id && m.id !== tempAssistantMsg.id
        ));
      }
    } finally {
      setIsStreaming(false);
      abortControllerRef.current = null;
    }
  };

  // Regenerate response
  const regenerateResponse = async () => {
    if (!activeConversation || isStreaming) return;

    setIsStreaming(true);

    // Find and remove last assistant message
    const lastAssistantIdx = [...messages].reverse().findIndex(m => m.role === 'assistant');
    if (lastAssistantIdx === -1) return;
    
    const actualIdx = messages.length - 1 - lastAssistantIdx;
    const messagesWithoutLast = messages.slice(0, actualIdx);
    
    // Add new placeholder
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

      if (!response.ok) {
        throw new Error('Failed to regenerate');
      }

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
            } catch (e) {
              // Ignore parse errors
            }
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
        console.error('Regenerate error:', error);
        toast.error('Failed to regenerate response');
      }
    } finally {
      setIsStreaming(false);
      abortControllerRef.current = null;
    }
  };

  // Stop streaming
  const stopStreaming = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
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
      onNewChat={createNewChat}
      onDeleteConversation={deleteConversation}
      onRenameConversation={renameConversation}
      user={user}
      userCredits={userCredits}
      onLogout={logout}
      onNavigateToPricing={() => navigate('/pricing')}
      loading={loadingConversations}
    />
  );

  return (
    <div className="flex h-screen bg-background relative">
      {/* Background */}
      <div className="bg-pattern" />
      <div className="gradient-subtle absolute inset-0 pointer-events-none" />
      
      {/* Desktop Sidebar */}
      <div className="hidden md:block w-80 flex-shrink-0 relative z-10">
        {sidebarContent}
      </div>

      {/* Mobile Sidebar */}
      <Sheet open={sidebarOpen} onOpenChange={setSidebarOpen}>
        <SheetContent side="left" className="p-0 w-80">
          {sidebarContent}
        </SheetContent>
      </Sheet>

      {/* Main Chat Area */}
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
          theme={theme}
          onThemeToggle={toggleTheme}
          user={user}
          userCredits={userCredits}
          onLogout={logout}
          onNavigateToPricing={() => navigate('/pricing')}
          mobileMenuButton={
            <Button
              variant="ghost"
              size="icon"
              className="md:hidden"
              onClick={() => setSidebarOpen(true)}
              data-testid="mobile-menu-button"
            >
              <Menu className="h-5 w-5" />
            </Button>
          }
        />

        <div className="flex-1 overflow-y-auto">
          {messages.length === 0 ? (
            <EmptyState selectedModel={selectedModel} models={models} />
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

        <Composer
          onSendMessage={sendMessage}
          onStopStreaming={stopStreaming}
          isStreaming={isStreaming}
          token={token}
        />
      </motion.div>
    </div>
  );
}
