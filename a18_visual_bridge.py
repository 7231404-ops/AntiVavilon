# -*- coding: utf-8 -*-

"""
A18 VISUAL BRIDGE

Связь Telegram Core -> Visual Dispatcher
"""

from a18_visual_dispatcher import telegram_visual_response


def handle_visual_command(text):

    return telegram_visual_response(text)
