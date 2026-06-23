import { motion } from 'framer-motion';
import { Button } from '../ui/button';
import { X, MessageSquare, Code, Megaphone, Zap, Bug, BookOpen, Repeat, PenTool, Search, Share2, Mail, Mic } from 'lucide-react';

const iconMap = {
  'message-square': MessageSquare,
  'code': Code,
  'bug': Bug,
  'zap': Zap,
  'book-open': BookOpen,
  'repeat': Repeat,
  'pen-tool': PenTool,
  'search': Search,
  'share-2': Share2,
  'mail': Mail,
  'megaphone': Megaphone,
  'mic': Mic
};

export default function SolutionPicker({ solutions, onSelect, onClose }) {
  const categories = [
    { key: 'chat', title: 'General', description: 'AI Chat', color: 'from-blue-500 to-cyan-500' },
    { key: 'code', title: 'Code Solutions', description: 'Development Tools', color: 'from-green-500 to-emerald-500' },
    { key: 'marketing', title: 'Marketing', description: 'Content & Growth', color: 'from-purple-500 to-pink-500' }
  ];

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm"
      onClick={onClose}
    >
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.9, opacity: 0 }}
        className="w-full max-w-4xl bg-card border border-border rounded-3xl p-6 shadow-2xl max-h-[80vh] overflow-y-auto"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-2xl font-bold font-display">Choose AI Solution</h2>
            <p className="text-muted-foreground">Select the type of assistance you need</p>
          </div>
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="h-5 w-5" />
          </Button>
        </div>

        <div className="space-y-8">
          {categories.map((category) => (
            <div key={category.key}>
              <div className="flex items-center gap-3 mb-4">
                <div className={`h-1 w-8 rounded-full bg-gradient-to-r ${category.color}`} />
                <h3 className="font-semibold text-lg">{category.title}</h3>
                <span className="text-sm text-muted-foreground">• {category.description}</span>
              </div>
              
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                {solutions[category.key]?.map((sol) => {
                  const IconComponent = iconMap[sol.icon] || MessageSquare;
                  return (
                    <motion.button
                      key={sol.key}
                      onClick={() => onSelect(sol.key)}
                      className="p-4 rounded-xl border border-border bg-background/50 hover:bg-secondary/80 hover:border-primary/30 transition-all text-left group"
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                    >
                      <div className="flex items-start gap-3">
                        <div className={`p-2 rounded-lg bg-gradient-to-br ${category.color} text-white`}>
                          <IconComponent className="h-4 w-4" />
                        </div>
                        <div>
                          <h4 className="font-medium group-hover:text-primary transition-colors">{sol.name}</h4>
                          <p className="text-xs text-muted-foreground mt-1">{sol.description}</p>
                        </div>
                      </div>
                    </motion.button>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </motion.div>
    </motion.div>
  );
}
