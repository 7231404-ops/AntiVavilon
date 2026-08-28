require('dotenv').config();
const express = require('express');
const fetch = require('node-fetch');

const app = express();
app.use(express.json());

const ACCOUNT_ID = process.env.ACCOUNT_ID;
const API_TOKEN = process.env.API_TOKEN;
const AI_MODEL = '@cf/qwen/qwen3.8-27b';

async function callAI(messages, options = {}) {
  // ... как выше
}

// Обработка webhook
app.post('/webhook', async (req, res) => {
  // ... как выше
});

// ... остальное
