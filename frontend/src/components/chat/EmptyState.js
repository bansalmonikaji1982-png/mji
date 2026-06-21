import { Sparkles, Zap, Brain, MessageSquare } from 'lucide-react';

export default function EmptyState({ selectedModel, models }) {
  const currentModel = models.find(m => m.key === selectedModel);

  return (
    <div className="empty-state gradient-subtle h-full">
      <div className="flex flex-col items-center max-w-md text-center animate-fade-in-up">
        <div className="h-16 w-16 rounded-2xl bg-primary/20 flex items-center justify-center mb-6">
          <Sparkles className="h-8 w-8 text-primary" />
        </div>
        
        <h2 className="text-2xl font-bold font-display mb-2">Welcome to Nive AI</h2>
        <p className="text-muted-foreground mb-8">
          Start a conversation with {currentModel?.name || 'our AI'} model. Ask anything!
        </p>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 w-full">
          <SuggestionCard
            icon={<Brain className="h-5 w-5" />}
            title="Reasoning"
            description="Complex problem solving"
          />
          <SuggestionCard
            icon={<MessageSquare className="h-5 w-5" />}
            title="Chat"
            description="Natural conversations"
          />
          <SuggestionCard
            icon={<Zap className="h-5 w-5" />}
            title="Fast"
            description="Quick responses"
          />
        </div>
      </div>
    </div>
  );
}

function SuggestionCard({ icon, title, description }) {
  return (
    <div className="p-4 rounded-xl border border-border bg-card/50 backdrop-blur text-left">
      <div className="h-10 w-10 rounded-lg bg-primary/10 flex items-center justify-center mb-3 text-primary">
        {icon}
      </div>
      <h3 className="font-medium mb-1">{title}</h3>
      <p className="text-sm text-muted-foreground">{description}</p>
    </div>
  );
}
