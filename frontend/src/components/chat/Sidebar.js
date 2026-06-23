import { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ScrollArea } from '../ui/scroll-area';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Badge } from '../ui/badge';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '../ui/dropdown-menu';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '../ui/dialog';
import { Skeleton } from '../ui/skeleton';
import { Sparkles, Plus, MoreHorizontal, Trash2, Pencil, LogOut, CreditCard, Zap, Code, Megaphone, MessageSquare, Crown } from 'lucide-react';
import PoweredBy from '../PoweredBy';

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
  chat: 'text-blue-500 bg-blue-500/10',
  code_generate: 'text-green-500 bg-green-500/10',
  code_debug: 'text-green-500 bg-green-500/10',
  code_optimize: 'text-green-500 bg-green-500/10',
  code_explain: 'text-green-500 bg-green-500/10',
  code_convert: 'text-green-500 bg-green-500/10',
  marketing_content: 'text-purple-500 bg-purple-500/10',
  marketing_seo: 'text-purple-500 bg-purple-500/10',
  marketing_social: 'text-purple-500 bg-purple-500/10',
  marketing_email: 'text-purple-500 bg-purple-500/10',
  marketing_ads: 'text-purple-500 bg-purple-500/10',
  marketing_brand: 'text-purple-500 bg-purple-500/10'
};

export default function Sidebar({
  conversations,
  activeConversation,
  onSelectConversation,
  onNewChat,
  onDeleteConversation,
  onRenameConversation,
  user,
  userCredits = 50,
  userPlan = 'free',
  onLogout,
  onNavigateToPricing,
  loading,
  solutions
}) {
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);
  const [renameConversationId, setRenameConversationId] = useState(null);
  const [renameTitle, setRenameTitle] = useState('');
  const inputRef = useRef(null);

  const handleRename = (conv) => {
    setRenameConversationId(conv.id);
    setRenameTitle(conv.title);
    setRenameDialogOpen(true);
  };

  const submitRename = () => {
    if (renameTitle.trim() && renameConversationId) {
      onRenameConversation(renameConversationId, renameTitle.trim());
      setRenameDialogOpen(false);
    }
  };

  const planColors = {
    free: 'bg-gray-500/10 text-gray-500',
    starter: 'bg-blue-500/10 text-blue-500',
    pro: 'bg-purple-500/10 text-purple-500',
    unlimited: 'bg-yellow-500/10 text-yellow-500'
  };

  return (
    <div className="sidebar h-full flex flex-col glass-strong">
      {/* Header */}
      <div className="p-4 border-b border-border/50">
        <motion.div 
          className="flex items-center gap-2 mb-4"
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
        >
          <div className="p-2 rounded-xl bg-primary/10 animate-pulse-glow">
            <Sparkles className="h-5 w-5 text-primary" />
          </div>
          <div>
            <h1 className="text-xl font-bold font-display">Nive AI</h1>
            <p className="text-[10px] text-muted-foreground">Code & Marketing Solutions</p>
          </div>
        </motion.div>
        
        <Button
          onClick={onNewChat}
          className="w-full justify-start gap-2 hover-lift"
          variant="outline"
          data-testid="sidebar-new-chat-button"
        >
          <Plus className="h-4 w-4" />
          New Chat
        </Button>
      </div>

      {/* Plan & Credits */}
      <div className="px-4 py-3 border-b border-border/50 space-y-2">
        <div className="flex items-center justify-between">
          <Badge className={`capitalize text-xs ${planColors[userPlan] || planColors.free}`}>
            {userPlan === 'pro' && <Crown className="h-3 w-3 mr-1" />}
            {userPlan} Plan
          </Badge>
          <Badge variant="outline" className="font-mono text-xs">
            <Zap className="h-3 w-3 mr-1 text-primary" />
            {userCredits === -1 ? '∞' : userCredits}
          </Badge>
        </div>
        <Button
          variant="ghost"
          size="sm"
          className="w-full text-xs text-muted-foreground hover:text-primary"
          onClick={onNavigateToPricing}
        >
          <CreditCard className="h-3 w-3 mr-1" />
          {userPlan === 'free' ? 'Upgrade Plan' : 'Manage Plan'}
        </Button>
        
        {/* Powered By Badge */}
        <div className="pt-2">
          <PoweredBy className="scale-90" variant="dark" />
        </div>
      </div>

      {/* Conversations List */}
      <ScrollArea className="flex-1 px-2 py-2">
        {loading ? (
          <div className="space-y-2 p-2">
            {[1, 2, 3].map(i => (
              <Skeleton key={i} className="h-12 w-full" />
            ))}
          </div>
        ) : conversations.length === 0 ? (
          <motion.div 
            className="text-center text-muted-foreground text-sm p-6"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            <div className="p-4 rounded-2xl bg-secondary/50 mb-3">
              <Sparkles className="h-8 w-8 mx-auto text-primary/50 mb-2" />
              <p className="font-medium">No conversations yet</p>
            </div>
            <p className="text-xs">Start with Code, Marketing or Chat!</p>
          </motion.div>
        ) : (
          <AnimatePresence>
            <div className="space-y-1">
              {conversations.map((conv, index) => {
                const solType = conv.solution_type || 'chat';
                const IconComponent = solutionIcons[solType] || MessageSquare;
                const colorClass = solutionColors[solType] || solutionColors.chat;
                
                return (
                  <motion.div
                    key={conv.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -20 }}
                    transition={{ delay: index * 0.03 }}
                    className={`group sidebar-item cursor-pointer ${
                      activeConversation?.id === conv.id ? 'active' : ''
                    }`}
                    onClick={() => onSelectConversation(conv)}
                    data-testid={`conversation-item-${conv.id}`}
                  >
                    <div className="flex items-center gap-2 flex-1 min-w-0">
                      <div className={`p-1.5 rounded-lg ${colorClass}`}>
                        <IconComponent className="h-3 w-3" />
                      </div>
                      <span className="truncate text-sm">{conv.title}</span>
                    </div>
                    
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button
                          variant="ghost"
                          size="icon"
                          className="h-6 w-6 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0"
                          onClick={(e) => e.stopPropagation()}
                        >
                          <MoreHorizontal className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end" className="glass">
                        <DropdownMenuItem onClick={(e) => { e.stopPropagation(); handleRename(conv); }}>
                          <Pencil className="h-4 w-4 mr-2" />
                          Rename
                        </DropdownMenuItem>
                        <DropdownMenuSeparator />
                        <DropdownMenuItem
                          className="text-destructive"
                          onClick={(e) => { e.stopPropagation(); onDeleteConversation(conv.id); }}
                        >
                          <Trash2 className="h-4 w-4 mr-2" />
                          Delete
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </motion.div>
                );
              })}
            </div>
          </AnimatePresence>
        )}
      </ScrollArea>

      {/* User Section */}
      <div className="p-4 border-t border-border/50">
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" className="w-full justify-start gap-3 hover-lift">
              <div className="h-9 w-9 rounded-full bg-gradient-to-br from-primary/30 to-primary/10 flex items-center justify-center border border-primary/20">
                <span className="text-sm font-semibold text-primary">
                  {user?.name?.charAt(0)?.toUpperCase() || 'U'}
                </span>
              </div>
              <div className="flex flex-col items-start min-w-0">
                <span className="truncate text-sm font-medium">{user?.name || 'User'}</span>
                <span className="text-xs text-muted-foreground truncate">{user?.email}</span>
              </div>
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-56 glass">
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

      {/* Rename Dialog */}
      <Dialog open={renameDialogOpen} onOpenChange={setRenameDialogOpen}>
        <DialogContent className="glass-strong">
          <DialogHeader>
            <DialogTitle>Rename conversation</DialogTitle>
          </DialogHeader>
          <Input
            ref={inputRef}
            value={renameTitle}
            onChange={(e) => setRenameTitle(e.target.value)}
            placeholder="Enter new title"
            onKeyDown={(e) => e.key === 'Enter' && submitRename()}
            className="mt-2"
          />
          <DialogFooter className="mt-4">
            <Button variant="outline" onClick={() => setRenameDialogOpen(false)}>Cancel</Button>
            <Button onClick={submitRename}>Save</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
