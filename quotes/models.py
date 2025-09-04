from django.db import models
from django.core.exceptions import ValidationError

class Quote(models.Model):
    text = models.TextField(unique=True)
    source = models.CharField(max_length=200)
    weight = models.PositiveIntegerField(default=1)
    views = models.PositiveIntegerField(default=0)
    likes = models.IntegerField(default=0)
    dislikes = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        # запретим больше 3 цитат для одного source (если новая или меняется source)
        qs = Quote.objects.filter(source__iexact=self.source)
        if self.pk:
            qs = qs.exclude(pk=self.pk)
        if qs.count() >= 3:
            raise ValidationError("Для этого источника уже есть 3 цитаты.")

    def __str__(self):
        return f"{self.text[:60]}... — {self.source}"
