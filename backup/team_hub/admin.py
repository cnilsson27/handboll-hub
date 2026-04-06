from django.contrib import admin
from .models import Player, TrainingBlock, TestResult, IndividualTalk, DailyLog, Shot

# Här använder vi den avancerade vyn för just Player (för att se ACWR)
@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('jersey_number', 'last_name', 'first_name', 'position', 'current_acwr')

    def current_acwr(self, obj):
        return obj.get_acwr()
    current_acwr.short_description = 'ACWR Status'

# Här registrerar vi resten av modellerna på det vanliga sättet
admin.site.register(TrainingBlock)
admin.site.register(TestResult)
admin.site.register(IndividualTalk)
admin.site.register(DailyLog)
admin.site.register(Shot)