from django import forms
from .models import Quote

class QuoteForm(forms.ModelForm):
    class Meta:
        model = Quote
        fields = ['text', 'source', 'weight']

    def clean(self):
        cleaned = super().clean()
        text = cleaned.get('text')
        source = cleaned.get('source')
        # Duplicate check (на всякий случай — unique уже в модели)
        if text and Quote.objects.filter(text__iexact=text).exists():
            raise forms.ValidationError("Такая цитата уже существует.")
        # limit per source
        if source and Quote.objects.filter(source__iexact=source).count() >= 3:
            raise forms.ValidationError("Нельзя добавлять более 3 цитат для одного источника.")
        return cleaned
