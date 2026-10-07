import fs from 'fs';
import path from 'path';
import { generateNetworkPassportPdf, NetworkObjectPassport } from './generatePassportPdf';

const BOT_TOKEN = process.env.BOT_TOKEN || process.env.TELEGRAM_BOT_TOKEN;
const CHAT_ID = process.env.CHAT_ID || process.env.ADMIN_ID;

// Заглушка получения данных узла (можно заменить запросом к API ГИС на MacBook)
export async function fetchNodeData(nodeQuery: string): Promise<NetworkObjectPassport> {
  const cleanName = nodeQuery.trim().toLowerCase().replace('уз.', '').replace('уз', '');
  
  return {
    id: `node-${cleanName}`,
    name: `уз.${cleanName}`,
    type: 'Тепловая камера',
    district: 'Городской округ Красногорск',
    status: 'В работе',
    coordinates: [55.83110, 37.32890],
    connectedPipes: [
      { pipeId: `p-${cleanName}1`, diameterMm: 200, lengthM: 45.2, material: 'Сталь 20' },
      { pipeId: `p-${cleanName}2`, diameterMm: 150, lengthM: 30.0, material: 'ППУ-ПЭ' }
    ]
  };
}

export async function sendPassportToTelegram(nodeQuery: string, targetChatId?: string | number) {
  const chatId = targetChatId || CHAT_ID;
  if (!BOT_TOKEN || !chatId) {
    throw new Error('BOT_TOKEN или CHAT_ID не настроены в .env');
  }

  console.log(`Формирование паспорта для: ${nodeQuery}...`);
  const nodeData = await fetchNodeData(nodeQuery);
  const pdfBuffer = await generateNetworkPassportPdf(nodeData);

  const fileName = `passport-${nodeData.name.replace('.', '')}.pdf`;
  const filePath = path.join(process.cwd(), fileName);
  fs.writeFileSync(filePath, pdfBuffer);

  const formData = new FormData();
  formData.append('chat_id', String(chatId));
  formData.append('caption', `📄 Технический паспорт объекта: ${nodeData.name} (${nodeData.district})`);
  
  const blob = new Blob([pdfBuffer], { type: 'application/pdf' });
  formData.append('document', blob, fileName);

  const response = await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendDocument`, {
    method: 'POST',
    body: formData,
  });

  const resJson = await response.json();
  if (!resJson.ok) {
    throw new Error(`Ошибка Telegram API: ${JSON.stringify(resJson)}`);
  }

  console.log(`Паспорт ${nodeData.name} успешно отправлен в Telegram!`);
  return resJson;
}

// Прямой запуск для проверки
if (process.argv[2]) {
  sendPassportToTelegram(process.argv[2]).catch(console.error);
}
