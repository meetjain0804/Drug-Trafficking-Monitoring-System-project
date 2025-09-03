# from django.contrib import admin

# # Register your models here.
# from .models import AlertKeyword
# admin.site.register(AlertKeyword)


from django.contrib import admin
from .models import AlertKeyword, TelegramAlert

@admin.register(AlertKeyword)
class AlertKeywordAdmin(admin.ModelAdmin):
    list_display = ('word', 'severity_score')
    search_fields = ('word',)

@admin.register(TelegramAlert)
class TelegramAlertAdmin(admin.ModelAdmin):
    list_display = ('keyword', 'message_text', 'sender_username', 'chat_name', 'date_detected')
    search_fields = ('message_text', 'sender_username', 'chat_name')
    list_filter = ('keyword', 'date_detected')
