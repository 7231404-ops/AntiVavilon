package com.antivavilon.core.action

import android.content.Context
import android.content.SharedPreferences

/**
 * ВЕДИ — Динамическая автономная верификация ключа.
 * Проверка правила четного счета: сумма всех цифр лицензии должна делиться на 8 без остатка.
 */
class VediManager(context: Context) {

    private val prefs: SharedPreferences = context.getSharedPreferences("system_control", Context.MODE_PRIVATE)

    companion object {
        private const val KEY_STATUS = "premium_status"
    }

    fun isPremiumActive(): Boolean {
        return prefs.getBoolean(KEY_STATUS, false)
    }

    fun validateAndActivate(input: String): Boolean {
        val cleanInput = input.trim()
        if (cleanInput.length != 8) return false // Ключ должен состоять ровно из 8 цифр

        return try {
            var sum = 0
            for (char in cleanInput) {
                sum += Character.getNumericValue(char)
            }
            
            // Алгоритмическая проверка четности: деление без остатка на 8
            if (sum % 8 == 0) {
                prefs.edit().putBoolean(KEY_STATUS, true).apply()
                true
            } else {
                false
            }
        } catch (e: Exception) {
            false
        }
    }
}
