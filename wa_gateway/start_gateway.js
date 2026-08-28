const { default: makeWASocket, useMultiFileAuthState } = require('@whiskeysockets/baileys');
const express = require('express');
const QRCode = require('qrcode');

const app = express();
app.use(express.json());

let sock;

async function start() {
    const { state, saveCreds } =
        await useMultiFileAuthState('auth_info_baileys');

    sock = makeWASocket({
        auth: state,
        printQRInTerminal: false
    });

    sock.ev.on('creds.update', saveCreds);

    sock.ev.on('connection.update', async (update) => {
        const { connection, qr, lastDisconnect } = update;

        if (qr) {
            console.log('==========================================');
            console.log('📱 НУЖНА АВТОРИЗАЦИЯ WHATSAPP');
            console.log('QR сохраняется в:');
            console.log(`${__dirname}/qr.png`);
            console.log('==========================================');

            try {
                await QRCode.toFile(
                    `${__dirname}/qr.png`,
                    qr,
                    {
                        width: 800,
                        margin: 2
                    }
                );

                console.log('✅ QR-КОД СОХРАНЁН: qr.png');
            } catch (err) {
                console.error('❌ QR ERROR:', err.message);
            }
        }

        if (connection === 'open') {
            console.log('==========================================');
            console.log('✅ WA GATEWAY АКТИВЕН И ГОТОВ К РАБОТЕ!');
            console.log('==========================================');

            try {
                require('fs').unlinkSync(`${__dirname}/qr.png`);
            } catch (_) {}
        }

        if (connection === 'close') {
            console.log('⚠️ WhatsApp connection closed');
            console.log(lastDisconnect?.error?.message || '');
        }
    });

    app.post('/send', async (req, res) => {
        const { phone, message } = req.body;

        try {
            if (!sock) {
                throw new Error('WhatsApp socket is not initialized');
            }

            const cleanPhone = String(phone).replace(/\D/g, '');

            if (!cleanPhone) {
                throw new Error('Invalid phone');
            }

            if (!message) {
                throw new Error('Message is required');
            }

            const jid = `${cleanPhone}@s.whatsapp.net`;

            await sock.sendMessage(jid, {
                text: String(message)
            });

            res.json({
                status: 'success',
                to: cleanPhone
            });

        } catch (err) {
            console.error('SEND ERROR:', err);

            res.status(500).json({
                status: 'error',
                error: err.message
            });
        }
    });

    app.get('/health', (req, res) => {
        res.json({
            status: 'ok',
            whatsapp: !!sock
        });
    });

    app.listen(3000, '127.0.0.1', () => {
        console.log('🚀 WA Gateway слушает 127.0.0.1:3000');
    });
}

start().catch(err => {
    console.error('❌ FATAL:', err);
    process.exit(1);
});
