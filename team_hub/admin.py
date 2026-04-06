from django.contrib import admin
from .models import Player, TrainingBlock, DailyLog, WellnessLog, PhysicalTest, Injury, ScoutingReport, Opponent

# Här använder vi den avancerade vyn för just Player (för att se ACWR)
@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('jersey_number', 'last_name', 'first_name', 'position', 'current_acwr')

    def current_acwr(self, obj):
        return obj.get_acwr()
    current_acwr.short_description = 'ACWR Status'

@admin.register(Opponent)
class OpponentAdmin(admin.ModelAdmin):
    list_display = ('name', 'league')

@admin.register(ScoutingReport)
class ScoutingReportAdmin(admin.ModelAdmin):
    list_display = ('opponent', 'title', 'date_created')
    list_filter = ('opponent',)

# Här registrerar vi resten av modellerna på det vanliga sättet
admin.site.register(TrainingBlock)
admin.site.register(DailyLog)
admin.site.register(WellnessLog)
admin.site.register(PhysicalTest)
admin.site.register(Injury)
admin.site.register(ScoutingReport)
admin.site.register(Opponent)