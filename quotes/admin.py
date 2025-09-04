from django.contrib import admin
from .models import Quote

@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ('short_text', 'source', 'weight', 'likes', 'dislikes', 'views', 'created_at')
    search_fields = ('text', 'source')

    def short_text(self, obj):
        return obj.text[:50]
    short_text.short_description = 'Цитата'
