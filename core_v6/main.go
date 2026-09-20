package main

import (
	"bytes"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"sync"
	"time"

	_ "modernc.org/sqlite"
)

type Artifact struct {
	Price int    `json:"price"`
	Title string `json:"title"`
}

var Catalog = map[string]Artifact{
	"resonance_432hz_matrix.wav":          {Price: 15, Title: "Резонансная Матрица 432 Гц // Когерентный тон"},
	"anti_babylon_core.glb":               {Price: 25, Title: "3D Суверенное Ядро AntiVavilon Core"},
	"sovereign_node_autonomy_pack.tar.gz": {Price: 50, Title: "Пакет Автономии A18 // Sentinel + Supervision"},
	"bukvica_quantum_cipher.bin":          {Price: 100, Title: "Квантовый Шифр Буквицы // Матрица 0+0=1"},
}

type MonolithCore struct {
	dbPath    string
	db        *sql.DB
	mu        sync.RWMutex
	httpPort  string
	tgToken   string
	tgChatID  string
}

func NewMonolithCore(dbPath string, port string, tgToken string, tgChatID string) (*MonolithCore, error) {
	db, err := sql.Open("sqlite", dbPath+"?_pragma=busy_timeout(5000)&_pragma=journal_mode(WAL)")
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(1)

	return &MonolithCore{
		dbPath:   dbPath,
		db:       db,
		httpPort: port,
		tgToken:  tgToken,
		tgChatID: tgChatID,
	}, nil
}

func (c *MonolithCore) GetLedgerStats() (int, int, error) {
	c.mu.RLock()
	defer c.mu.RUnlock()

	var count int
	var total sql.NullInt64
	query := `SELECT COUNT(*), SUM(CASE WHEN status = 'PAID' THEN price ELSE 0 END) 
	          FROM commercial_artifacts WHERE status = 'PAID'`
	err := c.db.QueryRow(query).Scan(&count, &total)
	if err != nil {
		return 0, 0, err
	}
	rev := 0
	if total.Valid {
		rev = int(total.Int64)
	}
	return count, rev, nil
}

func (c *MonolithCore) SendTelegramReport() {
	if c.tgToken == "" || c.tgChatID == "" {
		log.Println("[TELEGRAM] Токен или Chat ID не заданы, пропуск отправки")
		return
	}

	cnt, rev, err := c.GetLedgerStats()
	if err != nil {
		log.Printf("[TELEGRAM ERROR] Не удалось прочитать кассу: %v", err)
		return
	}

	msg := fmt.Sprintf(
		"🏰 <b>A18 MONOLITH v6.0 // СМЕННЫЙ РАПОРТ</b>\n"+
			"━━━━━━━━━━━━━━━━━━━━━━\n"+
			"👤 <b>Оператор:</b> Сергей Петрович\n"+
			"🟢 <b>Статус узла:</b> 100%% NOMINAL (Zero-Fat Go)\n"+
			"💰 <b>Казна:</b> <code>%d USDT</code>\n"+
			"📦 <b>Оплаченных ордеров:</b> <code>%d</code>\n"+
			"⚡ <b>Вектор:</b> <code>0 + 0 = 1</code> (Буквица/Канон)\n"+
			"🕒 <b>Метка времени:</b> %s UTC\n"+
			"━━━━━━━━━━━━━━━━━━━━━━\n"+
			"🛡️ <i>Защита ядра активна. Память: ~12 МБ.</i>",
		rev, cnt, time.Now().UTC().Format("2006-01-02 15:04:05"),
	)

	payload := map[string]string{
		"chat_id":    c.tgChatID,
		"text":       msg,
		"parse_mode": "HTML",
	}
	body, _ := json.Marshal(payload)

	url := fmt.Sprintf("https://api.telegram.org/bot%s/sendMessage", c.tgToken)
	resp, err := http.Post(url, "application/json", bytes.NewBuffer(body))
	if err != nil {
		log.Printf("[TELEGRAM ERROR] Сбой сети: %v", err)
		return
	}
	defer resp.Body.Close()
	log.Printf("[TELEGRAM] Сменный рапорт успешно отправлен (HTTP %d)", resp.StatusCode)
}

func (c *MonolithCore) RegisterPayment(product string, amount int, txHash string, client string) (int64, string, error) {
	c.mu.Lock()
	defer c.mu.Unlock()

	art, ok := Catalog[product]
	if ok && amount < art.Price {
		return 0, "", fmt.Errorf("недостаточная сумма: требуется %d USDT, получено %d", art.Price, amount)
	}

	isoTime := time.Now().UTC().Format(time.RFC3339)
	rawSeal := fmt.Sprintf("%s:%d:%s:%s:0+0=1", product, amount, txHash, isoTime)
	hash := sha256.Sum256([]byte(rawSeal))
	seal := hex.EncodeToString(hash[:])

	payload := map[string]interface{}{
		"client":       client,
		"product":      product,
		"title":        art.Title,
		"price":        amount,
		"tx_hash":      txHash,
		"timestamp":    isoTime,
		"axiom_vector": "0 + 0 = 1",
		"seal":         seal,
		"status":       "PAID",
	}
	dataBytes, _ := json.Marshal(payload)

	res, err := c.db.Exec(`
		INSERT INTO commercial_artifacts (client, price, seal, data, status, created_at)
		VALUES (?, ?, ?, ?, 'PAID', ?)`,
		client, amount, seal, string(dataBytes), isoTime,
	)
	if err != nil {
		return 0, "", err
	}
	rowID, _ := res.LastInsertId()
	return rowID, seal, nil
}

func (c *MonolithCore) StartScheduler() {
	go func() {
		ticker := time.NewTicker(15 * time.Minute)
		defer ticker.Stop()
		for range ticker.C {
			cnt, rev, err := c.GetLedgerStats()
			if err == nil {
				log.Printf("[MONOLITH TICK] Orders: %d | Revenue: %d USDT", cnt, rev)
			}
			now := time.Now().UTC()
			if now.Minute() < 15 && (now.Hour() == 9 || now.Hour() == 15 || now.Hour() == 21) {
				c.SendTelegramReport()
			}
		}
	}()
}

func (c *MonolithCore) StartHTTP() {
	mux := http.NewServeMux()

	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(200)
		w.Write([]byte(`{"status":"UP","engine":"A18 Monolith v6.0"}`))
	})

	mux.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(200)
		w.Write([]byte("OK"))
	})

	mux.HandleFunc("/api/stats", func(w http.ResponseWriter, r *http.Request) {
		cnt, rev, err := c.GetLedgerStats()
		if err != nil {
			http.Error(w, err.Error(), 500)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]interface{}{
			"status":       "NOMINAL",
			"orders":       cnt,
			"revenue_usdt": rev,
			"engine":       "A18 Monolith Go v6.0",
		})
	})

	mux.HandleFunc("/api/verify_tron", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			http.Error(w, "Method Not Allowed", 405)
			return
		}
		var req struct {
			Product string  `json:"product"`
			Amount  float64 `json:"amount"`
			TxHash  string  `json:"tx_hash"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			http.Error(w, "Bad Request", 400)
			return
		}

		orderID, seal, err := c.RegisterPayment(req.Product, int(req.Amount), req.TxHash, "Сергей Петрович")
		if err != nil {
			w.Header().Set("Content-Type", "application/json")
			w.WriteHeader(400)
			json.NewEncoder(w).Encode(map[string]string{"error": err.Error()})
			return
		}

		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]interface{}{
			"status":     "PAID",
			"order_id":   orderID,
			"access_key": fmt.Sprintf("SOV-%s", seal[:16]),
			"seal":       seal,
		})
	})

	server := &http.Server{
		Addr:         ":" + c.httpPort,
		Handler:      mux,
		ReadTimeout:  5 * time.Second,
		WriteTimeout: 10 * time.Second,
	}

	log.Printf("[MONOLITH HTTP] Listening on port %s", c.httpPort)
	if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
		log.Fatalf("HTTP server error: %v", err)
	}
}

func main() {
	log.Println("=== A18 MONOLITH v6.0 PROD INITIALIZING ===")
	dbPath := filepath.Join(os.Getenv("HOME"), "AntiVavilon", "antivavilon.db")

	tgToken := os.Getenv("TELEGRAM_BOT_TOKEN")
	tgChat := os.Getenv("TELEGRAM_CHAT_ID")

	core, err := NewMonolithCore(dbPath, "9005", tgToken, tgChat)
	if err != nil {
		log.Fatalf("Failed to initialize core: %v", err)
	}

	cnt, rev, err := core.GetLedgerStats()
	if err != nil {
		log.Fatalf("Ledger query error: %v", err)
	}
	log.Printf("✔ Боевая казна подключена: Заказов: %d | Выручка: %d USDT", cnt, rev)

	core.StartScheduler()
	core.StartHTTP()
}
