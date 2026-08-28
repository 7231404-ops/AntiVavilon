package com.antivavilon.core

import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // Инициализация нативного интерфейса контроля
        setContentView(R.layout.activity_main)

        val keyInput = findViewById<EditText>(R.id.key_input)
        val authButton = findViewById<Button>(R.id.auth_button)

        authButton.setOnClickListener {
            val enteredKey = keyInput.text.toString().trim()
            
            if (validateSlavicKey(enteredKey)) {
                Toast.makeText(this, "Доступ открыт. Контур синхронизирован. 🟢", Toast.LENGTH_LONG).show()
                // Здесь открывается панель монетизации и удаленного контроля нод
            } else {
                Toast.makeText(this, "Ошибка доступа. Нарушен Четный Исток. 🔴", Toast.LENGTH_LONG).show()
                keyInput.error = "Невалидный ключ авторизации"
            }
        }
    }

    /**
     * Автономная проверка ключа по правилу четного счета (кратность 8).
     * Защита от внешнего вмешательства: проверка идет локально на устройстве.
     */
    private fun validateSlavicKey(key: String): Boolean {
        if (key.length != 8) return false
        
        return try {
            val digits = key.map { it.toString().toInt() }
            val totalSum = digits.sum()
            
            // Замыкание круга: сумма всех цифр должна без остатка делиться на 8
            totalSum % 8 == 0
        } catch (e: Exception) {
            false
        }
    }
}
