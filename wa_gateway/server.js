const { default: makeWASocket, useMultiFileAuthState, DisconnectReason } = require('@whiskeysockets/baileys');
const qrcode = require('qrcode-terminal');
const QRCode = require('qrcode');
const express = require('express');
const fs = require('fs');
const path = require('path');
const { exec } = require('child_process');

const app = express();
app.use(express.json());

let sock;

async function connectToWhatsApp() {
    const { state, saveCreds } = await useMultiFileAuthState('auth_info_baileys');
    sock = makeWASocket({
        auth: state,
        printQRInTerminal: true
    });

    sock.ev.on('creds.update', saveCreds);

    sock.ev.on('connection.update', (update) => {
        const { connection, lastDisconnect, qr } = update;
        if (qr) {
            // Выводим QR в терминал
            console.log('⚡ СКАНИРУЙТЕ QR-КОД В WHATSAPP (Связанные устройства):');
            qrcode.generate(qr, { small: true });

            // Сохраняем QR в файл qr.png
            const filePath = path.join(__dirname, 'qr.png');
            QRCode.toFile(filePath, qr, {
                width: 600,
                margin: 1,
                color: { dark: '#000000', light: '#ffffff' }
            }, (err) => {
                if (err) {
                    console.error('❌ Ошибка сохранения QR в файл:', err);
                } else {
                    console.log(`📸 QR-код сохранён как ${filePath}. Откройте его в галерее и отсканируйте.`);
                }
            });
        }
        if (connection === 'close') {
            const shouldReconnect = lastDisconnect?.error?.output?.statusCode !== DisconnectReason.loggedOut;
            if (shouldReconnect) connectToWhatsApp();
        } else if (connection === 'open') {
            console.log('✅ WhatsApp Headless Gateway успешно подключен!');
            try { fs.unlinkSync(path.join(__dirname, 'qr.png')); } catch(e) {}
        }
    });

    sock.ev.on('messages.upsert', async (m) => {
        const msg = m.messages[0];
        if (!msg.key.fromMe && m.type === 'notify') {
            const from = msg.key.remoteJid.replace('@s.whatsapp.net', '');
            const text = msg.message?.conversation || msg.message?.extendedTextMessage?.text || '';
            if (text) {
                console.log(`📩 Ответ от +${from}: ${text}`);
                exec(`python3 ~/AntiVavilon/a18_outreach_engine.py --incoming "+${from}" "${text.replace(/"/g, '')}"`);
            }
        }
    });
}

app.post('/send', async (req, res) => {
    const { phone, message } = req.body;
    try {
        const jid = `${phone.replace(/\D/g, '')}@s.whatsapp.net`;
        await sock.sendMessage(jid, { text: message });
        res.json({ status: 'sent', to: phone });
    } catch (e) {
        res.status(500).json({ error: e.message });
    }
});

app.listen(3000, () => {
    console.log('🚀 WA REST API запущен на http://127.0.0.1:3000');
    connectToWhatsApp();
});
