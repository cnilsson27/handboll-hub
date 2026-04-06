from django.db import models
from django.contrib.auth.models import User

class Player(models.绩):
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