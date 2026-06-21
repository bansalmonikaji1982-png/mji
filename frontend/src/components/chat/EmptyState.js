import { motion } from 'framer-motion';
import { Sparkles, Zap, Brain, MessageSquare, Code, Image } from 'lucide-react';

export default function EmptyState({ selectedModel, models }) {
  const currentModel = models.find(m => m.key === selectedModel);

  const features = [
    { icon: <Brain className="h-5 w-5" />, title: "Reasoning", description: "Complex problem solving" },
    { icon: <MessageSquare className="h-5 w-5" />, title: "Chat", description: "Natural conversations" },
    { icon: <Code className="h-5 w-5" />, title: "Code", description: "Programming help" },
    { icon: <Zap className="h-5 w-5" />, title: "Fast", description: "Quick responses" },
  ];

  const suggestions = [
    "Explain quantum computing in simple terms",
    "Write a Python function to sort a list",
    "Help me brainstorm startup ideas",
    "What's the best way to learn AI?"
  ];

  return (
    <div className="empty-state gradient-subtle h-full">
      <motion.div 
        className="flex flex-col items-center max-w-2xl text-center px-4"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        {/* Logo */}
        <motion.div 
          className="h-20 w-20 rounded-3xl bg-gradient-to-br from-primary/20 to-primary/5 flex items-center justify-center mb-8 border border-primary/20"
          animate={{ 
            boxShadow: [
              "0 0 20px hsla(165, 72%, 45%, 0.2)",
              "0 0 40px hsla(165, 72%, 45%, 0.4)",
              "0 0 20px hsla(165, 72%, 45%, 0.2)"
            ]
          }}
          transition={{ duration: 2, repeat: Infinity }}
        >
          <Sparkles className="h-10 w-10 text-primary" />
        </motion.div>
        
        <motion.h2 
          className="text-3xl md:text-4xl font-bold font-display mb-3"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          Welcome to Nive AI
        </motion.h2>
        
        <motion.p 
          className="text-muted-foreground mb-10 text-lg"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
        >
          Start a conversation with <span className="text-primary font-medium">{currentModel?.name || 'AI'}</span> model
        </motion.p>

        {/* Feature Cards */}
        <motion.div 
          className="grid grid-cols-2 md:grid-cols-4 gap-3 w-full mb-10"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          {features.map((feature, index) => (
            <motion.div
              key={feature.title}
              className="p-4 rounded-2xl border border-border/50 bg-card/50 backdrop-blur text-left hover-lift cursor-default"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.5 + index * 0.1 }}
              whileHover={{ borderColor: 'hsl(var(--primary) / 0.5)' }}
            >
              <div className="h-10 w-10 rounded-xl bg-primary/10 flex items-center justify-center mb-3 text-primary">
                {feature.icon}
              </div>
              <h3 className="font-semibold mb-1">{feature.title}</h3>
              <p className="text-xs text-muted-foreground">{feature.description}</p>
            </motion.div>
          ))}
        </motion.div>

        {/* Suggestion Chips */}
        <motion.div
          className="w-full"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.8 }}
        >
          <p className="text-sm text-muted-foreground mb-3">Try asking:</p>
          <div className="flex flex-wrap justify-center gap-2">
            {suggestions.map((suggestion, index) => (
              <motion.button
                key={index}
                className="px-4 py-2 rounded-full text-sm bg-secondary/80 hover:bg-secondary border border-border/50 hover:border-primary/30 transition-all"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.9 + index * 0.1 }}
              >
                {suggestion}
              </motion.button>
            ))}
          </div>
        </motion.div>
      </motion.div>
    </div>
  );
}
