import fs from 'fs';
import path from 'path';
import PDFDocument from 'pdfkit';

export interface NetworkObjectPassport {
  id: string;
  name: string;
  type: string;
  district: string;
  status: string;
  yearBuilt?: number;
  coordinates: [number, number];
  connectedPipes: Array<{
    pipeId: string;
    diameterMm: number;
    lengthM: number;
    material: string;
  }>;
}

export function generateNetworkPassportPdf(data: NetworkObjectPassport): Promise<Buffer> {
  return new Promise((resolve, reject) => {
    const doc = new PDFDocument({ size: 'A4', margin: 40 });
    const chunks: Buffer[] = [];

    const fontRegularPath = path.join(process.cwd(), 'Roboto-Regular.ttf');
    const fontBoldPath = path.join(process.cwd(), 'Roboto-Bold.ttf');

    const hasCustomFonts = fs.existsSync(fontRegularPath) && fs.existsSync(fontBoldPath);

    if (hasCustomFonts) {
      doc.registerFont('CustomFont', fontRegularPath);
      doc.registerFont('CustomFontBold', fontBoldPath);
      doc.font('CustomFont');
    }

    doc.on('data', (chunk) => chunks.push(chunk));
    doc.on('end', () => resolve(Buffer.concat(chunks)));
    doc.on('error', reject);

    // Заголовок
    if (hasCustomFonts) doc.font('CustomFontBold');
    doc.fillColor('#0f172a').fontSize(18).text(`Технический паспорт: ${data.name}`, 40, 40);

    if (hasCustomFonts) doc.font('CustomFont');
    doc.fillColor('#64748b').fontSize(11).text(`Территория: ${data.district}`, 40, 65);
    doc.fillColor('#166534').fontSize(11).text(`Статус: ${data.status}`, 350, 65, { width: 200, align: 'right' });

    doc.moveTo(40, 85).lineTo(555, 85).strokeColor('#2563eb').lineWidth(2).stroke();

    // Блок параметров
    let y = 105;
    if (hasCustomFonts) doc.font('CustomFontBold');
    doc.fillColor('#1e293b').fontSize(13).text('Общие сведения', 40, y);
    y += 20;

    if (hasCustomFonts) doc.font('CustomFont');
    doc.fontSize(10).fillColor('#334155');
    doc.text(`Тип объекта: ${data.type}`, 40, y, { width: 250 });
    doc.text(`Координаты: ${data.coordinates[0].toFixed(5)}, ${data.coordinates[1].toFixed(5)}`, 300, y, { width: 250 });
    y += 18;

    doc.text(`Идентификатор: ${data.id}`, 40, y, { width: 250 });
    doc.text(`Система: Теплоснабжение`, 300, y, { width: 250 });
    y += 32;

    // Секция таблицы
    if (hasCustomFonts) doc.font('CustomFontBold');
    doc.fillColor('#1e293b').fontSize(13).text('Присоединенные участки сети', 40, y);
    y += 20;

    // Плашка заголовков
    doc.rect(40, y, 515, 22).fill('#f1f5f9');
    doc.fillColor('#0f172a').fontSize(9);
    doc.text('ID Участка', 50, y + 6, { width: 100 });
    doc.text('Ду (мм)', 160, y + 6, { width: 80 });
    doc.text('Длина (м)', 250, y + 6, { width: 80 });
    doc.text('Материал трубы', 340, y + 6, { width: 200 });
    y += 24;

    // Строки данных
    if (hasCustomFonts) doc.font('CustomFont');
    data.connectedPipes.forEach((pipe) => {
      doc.rect(40, y, 515, 20).strokeColor('#e2e8f0').lineWidth(0.5).stroke();
      doc.fillColor('#334155').fontSize(9);
      doc.text(pipe.pipeId, 50, y + 5, { width: 100 });
      doc.text(String(pipe.diameterMm), 160, y + 5, { width: 80 });
      doc.text(pipe.lengthM.toFixed(1), 250, y + 5, { width: 80 });
      doc.text(pipe.material, 340, y + 5, { width: 200 });
      y += 20;
    });

    doc.end();
  });
}
