import { useState } from 'react';
import { motion } from 'framer-motion';
import { Button } from '../ui/button';
import { Textarea } from '../ui/textarea';
import { Loader2, Sparkles, Download, Image as ImageIcon } from 'lucide-react';
import { toast } from 'sonner';

export default function ImageGenerator({ onGenerate, isGenerating }) {
  const [prompt, setPrompt] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!prompt.trim() || isGenerating) return;
    onGenerate(prompt);
  };

  const examplePrompts = [
    "A futuristic city skyline at sunset with flying cars",
    "A cat astronaut floating in space with Earth in the background",
    "A magical forest with glowing mushrooms and fireflies",
    "Abstract art with geometric shapes in vibrant colors"
  ];

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto p-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="max-w-3xl mx-auto"
        >
          {/* Header */}
          <div className="text-center mb-8">
            <motion.div
              className="inline-flex p-4 rounded-2xl bg-gradient-to-br from-purple-500 to-pink-500 mb-4"
              animate={{
                boxShadow: [
                  "0 0 20px rgba(168, 85, 247, 0.4)",
                  "0 0 40px rgba(168, 85, 247, 0.6)",
                  "0 0 20px rgba(168, 85, 247, 0.4)"
                ]
              }}
              transition={{ duration: 2, repeat: Infinity }}
            >
              <ImageIcon className="h-10 w-10 text-white" />
            </motion.div>
            <h2 className="text-3xl font-bold font-display mb-2">AI Image Generator</h2>
            <p className="text-muted-foreground">
              Powered by Gemini Nano Banana - Create stunning images from text
            </p>
          </div>

          {/* Example Prompts */}
          <div className="mb-6">
            <p className="text-sm text-muted-foreground mb-3">Try these examples:</p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {examplePrompts.map((example, i) => (
                <motion.button
                  key={i}
                  onClick={() => setPrompt(example)}
                  className="p-3 text-left text-sm rounded-lg bg-secondary/60 hover:bg-secondary border border-border hover:border-primary/30 transition-all"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                >
                  {example}
                </motion.button>
              ))}
            </div>
          </div>

          {/* Tips */}
          <div className="mb-6 p-4 rounded-xl bg-primary/5 border border-primary/10">
            <p className="text-sm font-medium mb-2">💡 Tips for better images:</p>
            <ul className="text-xs text-muted-foreground space-y-1">
              <li>• Be specific about style, colors, and mood</li>
              <li>• Include details about lighting and composition</li>
              <li>• Mention artistic style (realistic, cartoon, abstract, etc.)</li>
              <li>• Describe the scene and atmosphere</li>
            </ul>
          </div>
        </motion.div>
      </div>

      {/* Input Form */}
      <div className="border-t border-border p-4 bg-background/80 backdrop-blur-xl">
        <form onSubmit={handleSubmit} className="max-w-3xl mx-auto">
          <div className="flex gap-2">
            <Textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Describe the image you want to generate... (e.g., 'A serene mountain landscape at golden hour with a crystal clear lake')"
              className="resize-none min-h-[80px]"
              disabled={isGenerating}
            />
            <Button
              type="submit"
              disabled={!prompt.trim() || isGenerating}
              className="h-auto px-6"
            >
              {isGenerating ? (
                <>
                  <Loader2 className="h-5 w-5 animate-spin" />
                </>
              ) : (
                <>
                  <Sparkles className="h-5 w-5" />
                </>
              )}
            </Button>
          </div>
          <p className="text-xs text-muted-foreground mt-2">
            Each image generation costs 1 credit
          </p>
        </form>
      </div>
    </div>
  );
}
