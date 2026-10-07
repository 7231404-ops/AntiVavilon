import fs from 'fs';
import { generateNetworkPassportPdf } from './generatePassportPdf';

async function run() {
  console.log('Генерация PDF для уз.76...');
  const pdfBuffer = await generateNetworkPassportPdf({
    id: 'node-76',
    name: 'уз.76',
    type: 'Тепловая камера',
    district: 'Городской округ Красногорск',
    status: 'В работе',
    coordinates: [55.8311, 37.3289],
    connectedPipes: [
      { pipeId: 'p-101', diameterMm: 200, lengthM: 45.2, material: 'Сталь 20' },
      { pipeId: 'p-102', diameterMm: 150, lengthM: 30.0, material: 'ППУ-ПЭ' }
    ]
  });

  fs.writeFileSync('passport-uz76.pdf', pdfBuffer);
  console.log('Готово! Файл сохранен: passport-uz76.pdf');
}

run().catch(console.error);
