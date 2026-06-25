import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '../ui/collapsible';
import { Button } from '../ui/button';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '../ui/tooltip';
import { Copy, Check, RefreshCw, ChevronDown, Brain, User, Bot } from 'lucide-react';
import { toast } from 'sonner';

export default function MessageList({ messages, models, onCopyMessage, onRegenerateResponse, isStreaming }) {
  return (
    <div className="max-w-3xl mx-auto px-4 py-6 space-y-6">
      {messages.map((message, index) => (
        <Message
          key={message.id}
          message={message}
          models={models}
          onCopy={onCopyMessage}
          onRegenerate={onRegenerateResponse}
          isLast={index === messages.length - 1}
          isStreaming={isStreaming && message.isStreaming}
          canRegenerate={!isStreaming && message.role === 'assistant' && index === messages.length - 1}
        />
      ))}
    </div>
  );
}

function Message({ message, models, onCopy, onRegenerate, isLast, isStreaming, canRegenerate }) {
  const [copied, setCopied] = useState(false);
  const [thinkingOpen, setThinkingOpen] = useState(false);
  
  const isUser = message.role === 'user';
  const modelInfo = models?.find(m => m.key === message.model_key);

  const handleCopy = () => {
    onCopy(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`animate-fade-in-up ${isUser ? 'flex justify-end' : ''}`}>
      <div className={isUser ? 'message-user' : 'message-assistant'}>
        {/* Message Header */}
        <div className="flex items-center gap-2 mb-2">
          <div className={`h-6 w-6 rounded-full flex items-center justify-center ${
            isUser ? 'bg-secondary' : 'bg-primary/20'
          }`}>
            {isUser ? (
              <User className="h-3 w-3" />
            ) : (
              <Bot className="h-3 w-3 text-primary" />
            )}
          </div>
          <span className="text-xs text-muted-foreground">
            {isUser ? 'You' : modelInfo?.name || 'AI'}
          </span>
        </div>

        {/* Message Content */}
        <div className={`prose prose-sm max-w-none ${
          isStreaming ? 'streaming-cursor' : ''
        } dark:prose-invert`}>
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
              code({ node, inline, className, children, ...props}) {
                const match = /language-(\w+)/.exec(className || '');
                const language = match ? match[1] : '';
                
                if (!inline && language) {
                  return (
                    <CodeBlock
                      language={language}
                      code={String(children).replace(/\n$/, '')}
                    />
                  );
                }
                
                return (
                  <code className="rounded-md bg-secondary/60 px-1.5 py-0.5 text-[0.9em] border border-border" {...props}>
                    {children}
                  </code>
                );
              }
            }}
          >
            {message.content || (isStreaming ? '' : 'Thinking...')}
          </ReactMarkdown>
          
          {/* Generated Image Display */}
          {message.image_data && (
            <div className="mt-4">
              <img
                src={`data:image/png;base64,${message.image_data}`}
                alt="Generated"
                className="rounded-xl border border-border max-w-full h-auto shadow-lg"
              />
              <Button
                variant="outline"
                size="sm"
                className="mt-2"
                onClick={() => {
                  const link = document.createElement('a');
                  link.href = `data:image/png;base64,${message.image_data}`;
                  link.download = 'generated-image.png';
                  link.click();
                  toast.success('Image downloaded');
                }}
              >
                Download Image
              </Button>
            </div>
          )}
        </div>

        {/* Thinking/Reasoning Block */}
        {message.reasoning_content && (
          <Collapsible open={thinkingOpen} onOpenChange={setThinkingOpen}>
            <CollapsibleTrigger
              className="mt-3 inline-flex items-center gap-2 text-xs text-muted-foreground hover:text-foreground transition-colors"
              data-testid="thinking-collapsible-trigger"
            >
              <Brain className="h-3 w-3" />
              <span>Thinking</span>
              <ChevronDown className={`h-3 w-3 transition-transform ${thinkingOpen ? 'rotate-180' : ''}`} />
            </CollapsibleTrigger>
            <CollapsibleContent
              className="thinking-block"
              data-testid="thinking-collapsible-content"
            >
              {message.reasoning_content}
            </CollapsibleContent>
          </Collapsible>
        )}

        {/* Actions */}
        {!isUser && !isStreaming && message.content && (
          <div className="mt-3 flex items-center gap-2">
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="h-7 px-2"
                    onClick={handleCopy}
                    data-testid="message-copy-button"
                  >
                    {copied ? (
                      <Check className="h-3 w-3 text-green-500" />
                    ) : (
                      <Copy className="h-3 w-3" />
                    )}
                  </Button>
                </TooltipTrigger>
                <TooltipContent>Copy message</TooltipContent>
              </Tooltip>

              {canRegenerate && (
                <Tooltip>
                  <TooltipTrigger asChild>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="h-7 px-2"
                      onClick={onRegenerate}
                      data-testid="message-regenerate-button"
                    >
                      <RefreshCw className="h-3 w-3" />
                    </Button>
                  </TooltipTrigger>
                  <TooltipContent>Regenerate response</TooltipContent>
                </Tooltip>
              )}
            </TooltipProvider>
          </div>
        )}
      </div>
    </div>
  );
}

function CodeBlock({ language, code }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(code);
    setCopied(true);
    toast.success('Code copied!');
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="code-block-wrapper rounded-xl overflow-hidden border border-border my-4">
      <div className="code-block-header flex items-center justify-between">
        <span className="text-xs text-muted-foreground font-mono">{language}</span>
        <Button
          variant="ghost"
          size="sm"
          className="h-6 px-2"
          onClick={handleCopy}
          data-testid="codeblock-copy-button"
        >
          {copied ? (
            <Check className="h-3 w-3 text-green-500" />
          ) : (
            <Copy className="h-3 w-3" />
          )}
        </Button>
      </div>
      <SyntaxHighlighter
        style={oneDark}
        language={language}
        PreTag="div"
        customStyle={{
          margin: 0,
          padding: '1rem',
          background: 'hsl(var(--nive-ink-2))',
          fontSize: '0.875rem',
        }}
      >
        {code}
      </SyntaxHighlighter>
    </div>
  );
}
