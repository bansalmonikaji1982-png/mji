import { motion } from 'framer-motion';
import { Server, Cloud, Cpu } from 'lucide-react';

export default function PoweredBy({ className = '', variant = 'default' }) {
  const isDark = variant === 'dark';
  const textClasses = isDark ? 'text-gray-400' : 'text-muted-foreground';
  
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ delay: 0.5 }}
      className={`flex flex-col items-center gap-2 ${className}`}
      data-testid="powered-by-badge"
    >
      <div className="flex items-center gap-2">
        <div className="flex items-center gap-1.5">
          <Cpu className="h-3.5 w-3.5 text-green-500" />
          <span className={`text-xs font-medium ${textClasses}`}>NVIDIA Nemotron</span>
        </div>
        <span className={`text-xs ${textClasses}`}>·</span>
        <div className="flex items-center gap-1.5">
          <Server className="h-3.5 w-3.5 text-orange-500" />
          <span className={`text-xs font-medium ${textClasses}`}>AWS</span>
        </div>
        <span className={`text-xs ${textClasses}`}>·</span>
        <div className="flex items-center gap-1.5">
          <Cloud className="h-3.5 w-3.5 text-blue-500" />
          <span className={`text-xs font-medium ${textClasses}`}>Google Infrastructure</span>
        </div>
      </div>
      <p className={`text-[10px] ${textClasses}`}>Powered by cutting-edge AI infrastructure</p>
    </motion.div>
  );
}
