import { SmartProcessor } from './core/SmartProcessor';

export default {
  async fetch(request: Request, env: any): Promise<Response> {
    if (request.method === 'POST') {
      const update = await request.json();
      
      if (update.message?.text) {
        const userId = update.message.from.id.toString();
        const chatId = update.message.chat.id;
        const message = update.message.text;
        
        const processor = new SmartProcessor(env);
        const response = await processor.process(userId, message);
        
        await fetch(
          `https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/sendMessage`,
          {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              chat_id: chatId,
              text: response,
            }),
          }
        );
      }
    }
    
    return new Response('OK');
  }
};
