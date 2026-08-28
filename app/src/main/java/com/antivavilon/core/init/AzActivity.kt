package com.antivavilon.core.init

import android.app.Activity
import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import com.antivavilon.core.action.VediManager

class AzActivity : Activity() {

    private lateinit var vediManager: VediManager
    private lateinit var inputKey: EditText
    private lateinit var statusText: TextView
    private lateinit var actionButton: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_az)

        vediManager = VediManager(this)
        
        inputKey = findViewById(R.id.input_key)
        statusText = findViewById(R.id.status_text)
        actionButton = findViewById(R.id.action_button)

        обновитьИнтерфейс(vediManager.isPremiumActive())

        actionButton.setOnClickListener {
            val key = inputKey.text.toString().trim()
            if (vediManager.validateAndActivate(key)) {
                обновитьИнтерфейс(true)
            } else {
                statusText.text = "Ключ не принят. Доступ ограничен."
            }
        }
    }

    private fun обновитьИнтерфейс(isPremium: Boolean) {
        if (isPremium) {
            statusText.text = "Премиум режим активен. Функции разблокированы."
            inputKey.visibility = View.GONE
            actionButton.text = "Управление системой"
        } else {
            statusText.text = "Демонстрационный режим. Требуется ключ активации."
            actionButton.text = "Активировать"
        }
    }
}
