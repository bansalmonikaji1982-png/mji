import { motion } from 'framer-motion';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Switch } from '../ui/switch';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '../ui/dropdown-menu';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '../ui/tooltip';
import { Moon, Sun, LogOut, User, CreditCard, Zap, Crown, Code, Megaphone, MessageSquare, Download } from 'lucide-react';

const solutionIcons = {
  chat: MessageSquare,
  code_generate: Code,
  code_debug: Code,
  code_optimize: Code,
  code_explain: Code,
  code_convert: Code,
  marketing_content: Megaphone,
  marketing_seo: Megaphone,
  marketing_social: Megaphone,
  marketing_email: Megaphone,
  marketing_ads: Megaphone,
  marketing_brand: Megaphone
};

const solutionColors = {
  chat: 'text-blue-500',
  code_generate: 'text-green-500',
  code_debug: 'text-green-500',
  code_optimize: 'text-green-500',
  code_explain: 'text-green-500',
  code_convert: 'text-green-500',
  marketing_content: 'text-purple-500',
  marketing_seo: 'text-purple-500',
  marketing_social: 'text-purple-500',
  marketing_email: 'text-purple-500',
  marketing_ads: 'text-purple-500',
  marketing_brand: 'text-purple-500'
};

export default function ChatHeader({
  models,
  selectedModel,
  onModelChange,
  solutions,
  selectedSolution,
  onSolutionChange,
  theme,
  onThemeToggle,
  user,
  userCredits = 50,
  userPlan = 'free',
  onLogout,
  onNavigateToPricing,
  mobileMenuButton,
  onExport,
  hasActiveConversation
}) {
  const allSolutions = [...(solutions?.chat || []), ...(solutions?.code || []), ...(solutions?.marketing || [])];
  const currentSolution = allSolutions.find(s => s.key === selectedSolution);
  const SolutionIcon = solutionIcons[selectedSolution] || MessageSquare;

  return (
    <motion.header 
      className="h-14 sm:h-16 border-b border-border/50 flex items-center justify-between px-2 sm:px-4 bg-background/80 backdrop-blur-xl"
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <div className="flex items-center gap-1 sm:gap-2 min-w-0 flex-1">
        {mobileMenuButton}
        
        {/* Solution Selector - Responsive width */}
        <Select value={selectedSolution} onValueChange={onSolutionChange}>
          <SelectTrigger className="w-[120px] sm:w-[160px] glass border-border/50 text-xs sm:text-sm">
            <div className="flex items-center gap-1 sm:gap-2 min-w-0">
              <SolutionIcon className={`h-3 w-3 sm:h-4 sm:w-4 flex-shrink-0 ${solutionColors[selectedSolution] || ''}`} />
              <SelectValue placeholder="Solution" className="truncate" />
            </div>
          </SelectTrigger>
          <SelectContent className="glass-strong max-h-[400px]">
            {solutions?.chat?.length > 0 && (
              <>
                <div className="px-2 py-1 text-xs font-semibold text-muted-foreground">General</div>
                {solutions.chat.map(sol => (
                  <SelectItem key={sol.key} value={sol.key}>
                    <div className="flex items-center gap-2">
                      <MessageSquare className="h-4 w-4 text-blue-500" />
                      <span>{sol.name}</span>
                    </div>
                  </SelectItem>
                ))}
              </>
            )}
            {solutions?.code?.length > 0 && (
              <>
                <div className="px-2 py-1 text-xs font-semibold text-muted-foreground mt-2">Code Solutions</div>
                {solutions.code.map(sol => (
                  <SelectItem key={sol.key} value={sol.key}>
                    <div className="flex items-center gap-2">
                      <Code className="h-4 w-4 text-green-500" />
                      <span>{sol.name}</span>
                    </div>
                  </SelectItem>
                ))}
              </>
            )}
            {solutions?.marketing?.length > 0 && (
              <>
                <div className="px-2 py-1 text-xs font-semibold text-muted-foreground mt-2">Marketing</div>
                {solutions.marketing.map(sol => (
                  <SelectItem key={sol.key} value={sol.key}>
                    <div className="flex items-center gap-2">
                      <Megaphone className="h-4 w-4 text-purple-500" />
                      <span>{sol.name}</span>
                    </div>
                  </SelectItem>
                ))}
              </>
            )}
          </SelectContent>
        </Select>
        
        {/* Model Selector - Hidden on very small screens */}
        <Select value={selectedModel} onValueChange={onModelChange}>
          <SelectTrigger className="w-[100px] sm:w-[140px] glass border-border/50 text-xs sm:text-sm" data-testid="model-select">
            <SelectValue placeholder="Model" className="truncate" />
          </SelectTrigger>
          <SelectContent className="glass-strong">
            {models.map((model) => (
              <SelectItem key={model.key} value={model.key} data-testid={`model-option-${model.key}`} className="text-xs sm:text-sm">
                <div className="flex items-center gap-2">
                  <span className="font-medium">{model.name}</span>
                  {model.key === 'ultra' && <Crown className="h-3 w-3 text-yellow-500" />}
                </div>
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="flex items-center gap-1 sm:gap-3 flex-shrink-0">
        {/* Plan Badge */}
        <Badge variant="outline" className="hidden sm:flex capitalize text-xs">
          {userPlan}
        </Badge>

        {/* Credits */}
        <TooltipProvider>
          <Tooltip>
            <TooltipTrigger asChild>
              <motion.button
                onClick={onNavigateToPricing}
                className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-primary/10 border border-primary/20 hover:bg-primary/20 transition-colors"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Zap className="h-4 w-4 text-primary" />
                <span className="text-sm font-medium">{userCredits === -1 ? '∞' : userCredits}</span>
              </motion.button>
            </TooltipTrigger>
            <TooltipContent>Credits • Click to upgrade</TooltipContent>
          </Tooltip>
        </TooltipProvider>

        {/* Theme */}
        <div className="hidden sm:flex items-center gap-2 p-1 rounded-full bg-secondary/50">
          <Sun className="h-4 w-4 text-muted-foreground" />
          <Switch checked={theme === 'dark'} onCheckedChange={onThemeToggle} data-testid="theme-toggle-switch" />
          <Moon className="h-4 w-4 text-muted-foreground" />
        </div>
        
        {/* Export Button */}
        {hasActiveConversation && onExport && (
          <TooltipProvider>
            <Tooltip>
              <TooltipTrigger asChild>
                <Button variant="ghost" size="icon" onClick={() => onExport('pdf')}>
                  <Download className="h-4 w-4" />
                </Button>
              </TooltipTrigger>
              <TooltipContent>Export conversation as PDF</TooltipContent>
            </Tooltip>
          </TooltipProvider>
        )}

        {/* User */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon" className="hidden md:flex">
              <motion.div 
                className="h-9 w-9 rounded-full bg-gradient-to-br from-primary/30 to-primary/10 flex items-center justify-center border border-primary/20"
                whileHover={{ scale: 1.1 }}
              >
                <span className="text-sm font-semibold text-primary">
                  {user?.name?.charAt(0)?.toUpperCase() || user?.email?.charAt(0)?.toUpperCase() || 'U'}
                </span>
              </motion.div>
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="glass-strong">
            <DropdownMenuItem className="text-muted-foreground" disabled>
              <User className="h-4 w-4 mr-2" />
              {user?.email}
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={onNavigateToPricing}>
              <CreditCard className="h-4 w-4 mr-2" />
              Upgrade Plan
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={onLogout} className="text-destructive">
              <LogOut className="h-4 w-4 mr-2" />
              Sign out
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </motion.header>
  );
}
