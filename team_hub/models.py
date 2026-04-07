from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from django.db.models import Avg, Sum
from django.utils import timezone

class Player(models.Model):
    # Kopplar spelaren till ett inloggningskonto i Django
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    
    first_name = models.CharField(max_length=50, verbose_name="Förnamn")
    last_name = models.CharField(max_length=50, verbose_name="Efternamn")
    jersey_number = models.IntegerField(verbose_name="Tröjnummer")
    
    POSITION_CHOICES = [
        ('M6', 'Mittsexa'),
        ('V6', 'Vänstersexa'),
        ('H6', 'Högersexa'),
        ('V9', 'Vänsternia'),
        ('M9', 'Mittnia'),
        ('H9', 'Högernia'),
        ('MV', 'Målvakt'),
    ]
    position = models.CharField(max_length=2, choices=POSITION_CHOICES, verbose_name="Position")
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} (#{self.jersey_number})"

    def get_acwr(self):
        today = timezone.now().date()
        
        # 1. Akut belastning (senaste 7 dagarna)
        seven_days_ago = today - timedelta(days=7)
        acute_logs = self.daily_logs.filter(date__range=[seven_days_ago, today])
        # Vi summerar (RPE * Duration) för varje dag och tar snittet över 7 dagar
        acute_load = sum(log.training_load for log in acute_logs) / 7

        # 2. Kronisk belastning (senaste 28 dagarna)
        twenty_eight_days_ago = today - timedelta(days=28)
        chronic_logs = self.daily_logs.filter(date__range=[twenty_eight_days_ago, today])
        chronic_load = sum(log.training_load for log in chronic_logs) / 28

        # 3. Beräkna Ratio
        if chronic_load > 0:
            ratio = acute_load / chronic_load
            return round(ratio, 2)
        return 0
    
    def get_readiness_score(self):
        """ Räknar ut spelarens redo-grad (0-100%) baserat på Wellness + ACWR """
        from django.utils import timezone
        
        today = timezone.now().date()
        # 1. Kolla om spelaren har fyllt i morgonens dagsform
        wellness = self.wellness_logs.filter(date=today).first()
        
        if not wellness:
            return None # Om de inte fyllt i dagsform kan vi inte ge en poäng
            
        # 2. Räkna ut baspoäng (Max 20 poäng = 100%)
        # Exempel: 15 poäng / 20 = 0.75 -> 75%
        base_score = (wellness.total_score / 20.0) * 100
        
        # 3. Kolla belastningen och ge eventuella straffpoäng
        acwr = self.get_acwr()
        penalty = 0
        
        if acwr > 1.5:
            penalty = 30  # Röd zon! Dra av 30% för skaderisk
        elif acwr > 1.3:
            penalty = 15  # Gul zon. Dra av 15%
        elif acwr > 0 and acwr < 0.8:
            penalty = 10  # Grå zon (undertränad). Dra av 10%
            
        # 4. Räkna ut slutgiltig poäng (Se till att det stannar mellan 0 och 100)
        final_score = max(0, min(100, base_score - penalty))
        
        return int(final_score)

    # Strava-fält
    strava_access_token = models.CharField(max_length=255, blank=True, null=True)
    strava_refresh_token = models.CharField(max_length=255, blank=True, null=True)
    strava_expires_at = models.DateTimeField(blank=True, null=True)
    strava_athlete_id = models.IntegerField(blank=True, null=True)

    def has_strava(self):
        return self.strava_refresh_token is not None

class TrainingBlock(models.Model):
    """ För din årsplanering (Makro/Mikro-cykler) """
    name = models.CharField(max_length=100, verbose_name="Blockets namn (t.ex. Tung Fys)")
    start_date = models.DateField(verbose_name="Startdatum")
    end_date = models.DateField(verbose_name="Slutdatum")
    focus_area = models.TextField(verbose_name="Fokusområde/Målsättning med blocket")
    
    def __str__(self):
        return f"{self.name} ({self.start_date} till {self.end_date})"


class TestResult(models.Model):
    """ Spelarstatistik och fysiska tester """
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='test_results')
    date = models.DateField(verbose_name="Testdatum")
    
    TEST_CHOICES = [
        ('BEEP', 'Beep-test'),
        ('YOYO', 'Yo-Yo IR2'),
        ('SQUAT', 'Knäböj 1RM (kg)'),
        ('BENCH', 'Bänkpress 1RM (kg)'),
        ('JUMP', 'CMJ Spänst (cm)'),
    ]
    test_type = models.CharField(max_length=10, choices=TEST_CHOICES, verbose_name="Typ av test")
    result_value = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="Resultat (Siffra)")
    
    def __str__(self):
        return f"{self.player} - {self.get_test_type_display()}: {self.result_value}"


class IndividualTalk(models.Model):
    """ Uppföljande individuella samtal """
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='talks')
    date = models.DateField(verbose_name="Datum för samtal")
    agreed_goals = models.TextField(verbose_name="Överenskomna mål")
    coach_notes = models.TextField(verbose_name="Coach-anteckningar (Interna)")
    
    def __str__(self):
        return f"Samtal med {self.player} ({self.date})"


class DailyLog(models.Model):
    """ För Load Management (RPE x Minuter) """
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='daily_logs')
    date = models.DateField()
    rpe = models.IntegerField(help_text="Upplevd ansträngning 1-10")
    duration = models.IntegerField(help_text="Träningstid i minuter")
    
    @property
    def training_load(self):
        return self.rpe * self.duration

    def __str__(self):
        return f"{self.player} - {self.date} (Load: {self.training_load})"


class Shot(models.Model):
    """ För skottstatistik och heatmap """
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='shots')
    date = models.DateField(auto_now_add=True)
    x_coordinate = models.FloatField(help_text="Position på plan bredd (0-100)")
    y_coordinate = models.FloatField(help_text="Position på plan längd (0-100)")
    is_goal = models.BooleanField(default=False)
    shot_type = models.CharField(max_length=20, choices=[
        ('9m', '9-meter'), ('6m', '6-meter'), ('kant', 'Kantavslut'), ('genombrott', 'Genombrott')
    ])

class WellnessLog(models.Model):
    """ För att mäta spelarens dagliga mående (Readiness) """
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='wellness_logs')
    date = models.DateField(default=timezone.now)
    
    sleep = models.IntegerField(help_text="Sömnkvalitet (1=Dålig, 5=Fantastisk)")
    stress = models.IntegerField(help_text="Stressnivå (1=Mycket stressad, 5=Helt lugn)")
    energy = models.IntegerField(help_text="Energinivå (1=Helt slut, 5=Full av energi)")
    soreness = models.IntegerField(help_text="Kroppskänsla/Träningsvärk (1=Mycket stel, 5=Helt fräsch)")

    class Meta:
        unique_together = ['player', 'date']

    @property
    def total_score(self):
        return self.sleep + self.stress + self.energy + self.soreness

    def __str__(self):
        return f"Wellness: {self.player} ({self.date})"
   
   
class PhysicalTest(models.Model):
    """ För att spåra fysisk utveckling (Personbästa) """
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='physical_tests')
    date = models.DateField(default=timezone.now)
    
    # Maxstyrka (1RM i kg) - null=True betyder att det är okej att lämna tomt
    bench_press = models.FloatField(null=True, blank=True, help_text="Bänkpress 1RM (kg)")
    squat = models.FloatField(null=True, blank=True, help_text="Knäböj 1RM (kg)")
    clean = models.FloatField(null=True, blank=True, help_text="Frivändning 1RM (kg)")
    
    # Explosivitet och Kondition
    cmj = models.FloatField(null=True, blank=True, help_text="Spänst CMJ (cm)")
    yoyo_level = models.FloatField(null=True, blank=True, help_text="Yo-Yo test (Nivå)")

    class Meta:
        # Sorterar så att det nyaste testet alltid hamnar överst
        ordering = ['-date']

    def __str__(self):
        return f"Fystest: {self.player} ({self.date})"
    
class Injury(models.Model):
    """ För att spåra skador och ge spelarna rehab-scheman """
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='injuries')
    
    body_part = models.CharField(max_length=100, help_text="T.ex. Höger knä, Vänster axel")
    date_injured = models.DateField(default=timezone.now)
    
    # Om is_active är True, visas rehab-planen för spelaren
    is_active = models.BooleanField(default=True, help_text="Kryssa ur när spelaren är frisk")
    rehab_plan = models.TextField(blank=True, help_text="Beskriv rehab-övningarna här...")

    class Meta:
        ordering = ['-date_injured']

    def __str__(self):
        status = "AKTIV" if self.is_active else "LÄKT"
        return f"{self.player} - {self.body_part} ({status})"
    
class Opponent(models.Model):
    name = models.CharField(max_length=100, verbose_name="Lagnamn")
    league = models.CharField(max_length=100, blank=True, verbose_name="Liga/Serie")
    
    # Övergripande analys
    strengths = models.TextField(blank=True, verbose_name="Styrkor")
    weaknesses = models.TextField(blank=True, verbose_name="Svagheter")
    
    # Taktiska detaljer
    offensive_style = models.TextField(blank=True, verbose_name="Anfallsspel (t.ex. 7-6, starter)")
    defensive_style = models.TextField(blank=True, verbose_name="Försvarsspel (t.ex. 6-0, 5-1)")
    
    def __str__(self):
        return self.name

class ScoutingReport(models.Model):
    opponent = models.ForeignKey(Opponent, on_delete=models.CASCADE, related_name='reports')
    title = models.CharField(max_length=200, verbose_name="Rubrik (t.ex. 'Inför seriestart')")
    date_created = models.DateField(auto_now_add=True)
    video_link = models.URLField(blank=True, null=True, verbose_name="Länk till SolidSport/YouTube")
    key_players = models.TextField(blank=True, verbose_name="Spelare att punktmarkera/se upp för")
    coach_notes = models.TextField(verbose_name="Matchplan & Instruktioner")

    def __str__(self):
        return f"{self.opponent.name} - {self.title}"
