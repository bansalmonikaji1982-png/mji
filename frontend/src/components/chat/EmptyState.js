import { motion } from 'framer-motion';
import { Sparkles, Zap, Brain, MessageSquare, Code, Megaphone, Bug, Search, PenTool, Mail, Share2 } from 'lucide-react';
import PoweredBy from '../PoweredBy';

const solutionSuggestions = {
  chat: [
    "Explain quantum computing in simple terms",
    "Help me brainstorm startup ideas",
    "What's the best way to learn AI?",
    "Write a creative story about space"
  ],
  code_generate: [
    "Write a REST API in Python with FastAPI",
    "Create a React component for a todo list",
    "Build a MongoDB connection helper function",
    "Generate a responsive navbar with Tailwind CSS"
  ],
  code_debug: [
    "Why isn't my async function returning data?",
    "Fix this React useEffect infinite loop",
    "Debug my SQL query that's too slow",
    "Help me fix this CORS error"
  ],
  code_optimize: [
    "Optimize this database query for performance",
    "Make this React component more efficient",
    "Improve the time complexity of my algorithm",
    "Reduce the bundle size of my app"
  ],
  code_explain: [
    "Explain how async/await works in JavaScript",
    "What does this regex pattern do?",
    "Walk me through this sorting algorithm",
    "How does React's virtual DOM work?"
  ],
  code_convert: [
    "Convert this Python code to JavaScript",
    "Rewrite this class component as a hook",
    "Translate this SQL to MongoDB query",
    "Convert REST API to GraphQL"
  ],
  marketing_content: [
    "Write a blog post about AI in business",
    "Create a product description for my SaaS",
    "Generate landing page copy that converts",
    "Write a compelling about us page"
  ],
  marketing_seo: [
    "Optimize my landing page for SEO",
    "Generate meta descriptions for my pages",
    "Find keywords for my tech blog",
    "Create SEO-friendly headings"
  ],
  marketing_social: [
    "Write 5 LinkedIn posts about AI trends",
    "Create Twitter thread about my product launch",
    "Generate Instagram captions for my brand",
    "Write a viral TikTok script"
  ],
  marketing_email: [
    "Write a welcome email sequence",
    "Create a product launch email",
    "Generate re-engagement email campaign",
    "Write a newsletter about industry news"
  ],
  marketing_ads: [
    "Write Google Ads for my SaaS product",
    "Create Facebook ad copy that converts",
    "Generate headlines for A/B testing",
    "Write retargeting ad copy"
  ],
  marketing_brand: [
    "Develop a brand voice guide",
    "Create tagline options for my startup",
    "Write brand positioning statement",
    "Generate company mission statements"
  ]
};

const solutionInfo = {
  chat: { icon: MessageSquare, title: "AI Chat", color: "blue", description: "General AI conversation" },
  code_generate: { icon: Code, title: "Code Generator", color: "green", description: "Generate code in any language" },
  code_debug: { icon: Bug, title: "Code Debugger", color: "green", description: "Find and fix bugs" },
  code_optimize: { icon: Zap, title: "Code Optimizer", color: "green", description: "Improve performance" },
  code_explain: { icon: Brain, title: "Code Explainer", color: "green", description: "Understand code better" },
  code_convert: { icon: Code, title: "Code Converter", color: "green", description: "Convert between languages" },
  marketing_content: { icon: PenTool, title: "Content Writer", color: "purple", description: "Create marketing content" },
  marketing_seo: { icon: Search, title: "SEO Optimizer", color: "purple", description: "Rank higher in search" },
  marketing_social: { icon: Share2, title: "Social Media", color: "purple", description: "Engage your audience" },
  marketing_email: { icon: Mail, title: "Email Marketing", color: "purple", description: "Convert with emails" },
  marketing_ads: { icon: Megaphone, title: "Ad Copy", color: "purple", description: "Ads that convert" },
  marketing_brand: { icon: Sparkles, title: "Brand Voice", color: "purple", description: "Build your brand" }
};

export default function EmptyState({ selectedModel, models, selectedSolution, solutions, onSolutionChange }) {
  const currentModel = models?.find(m => m.key === selectedModel);
  const info = solutionInfo[selectedSolution] || solutionInfo.chat;
  const suggestions = solutionSuggestions[selectedSolution] || solutionSuggestions.chat;
  const Icon = info.icon;

  const colorClasses = {
    blue: "from-blue-500 to-cyan-500",
    green: "from-green-500 to-emerald-500",
    purple: "from-purple-500 to-pink-500"
  };

  return (
    <div className="empty-state gradient-subtle h-full">
      <motion.div 
        className="flex flex-col items-center max-w-3xl text-center px-4"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        {/* Logo */}
        <motion.div 
          className={`h-20 w-20 rounded-3xl bg-gradient-to-br ${colorClasses[info.color]} flex items-center justify-center mb-6 shadow-lg`}
          animate={{ 
            boxShadow: [
              "0 0 20px rgba(45, 212, 191, 0.2)",
              "0 0 40px rgba(45, 212, 191, 0.4)",
              "0 0 20px rgba(45, 212, 191, 0.2)"
            ]
          }}
          transition={{ duration: 2, repeat: Infinity }}
        >
          <Icon className="h-10 w-10 text-white" />
        </motion.div>
        
        <motion.h2 
          className="text-3xl md:text-4xl font-bold font-display mb-2"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          {info.title}
        </motion.h2>
        
        <motion.p 
          className="text-muted-foreground mb-2 text-lg"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
        >
          {info.description}
        </motion.p>

        <motion.p 
          className="text-sm text-muted-foreground mb-2"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.35 }}
        >
          Using <span className="text-primary font-medium">{currentModel?.name || 'AI'}</span> model
        </motion.p>
        
        {/* Powered By Badge */}
        <PoweredBy className="mb-8" />

        {/* Quick Solution Switchers */}
        <motion.div 
          className="flex flex-wrap justify-center gap-2 mb-8"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.4 }}
        >
          {Object.entries(solutionInfo).slice(0, 6).map(([key, sol]) => {
            const SolIcon = sol.icon;
            const isActive = key === selectedSolution;
            return (
              <motion.button
                key={key}
                onClick={() => onSolutionChange?.(key)}
                className={`px-3 py-2 rounded-lg text-sm flex items-center gap-2 transition-all ${
                  isActive 
                    ? 'bg-primary text-primary-foreground' 
                    : 'bg-secondary/60 hover:bg-secondary'
                }`}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <SolIcon className="h-4 w-4" />
                {sol.title}
              </motion.button>
            );
          })}
        </motion.div>

        {/* Suggestions */}
        <motion.div
          className="w-full"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
        >
          <p className="text-sm text-muted-foreground mb-3">Try asking:</p>
          <div className="flex flex-wrap justify-center gap-2">
            {suggestions.map((suggestion, index) => (
              <motion.button
                key={index}
                className="px-4 py-2 rounded-full text-sm bg-secondary/80 hover:bg-secondary border border-border/50 hover:border-primary/30 transition-all max-w-[280px] truncate"
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.6 + index * 0.1 }}
                title={suggestion}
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
