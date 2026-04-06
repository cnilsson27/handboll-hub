from django import forms
from .models import DailyLog, WellnessLog, PhysicalTest, Injury

class DailyLogForm(forms.ModelForm):
    class Meta:
        model = DailyLog
        fields = ['player', 'date', 'rpe', 'duration']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'player': forms.Select(attrs={'class': 'form-select'}),
            'rpe': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 10}),
            'duration': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Minuter'}),
        }

class PlayerDailyLogForm(forms.ModelForm):
    class Meta:
        model = DailyLog
        fields = ['date', 'rpe', 'duration']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-control-lg'}),
            'rpe': forms.NumberInput(attrs={'class': 'form-control form-control-lg', 'min': 1, 'max': 10, 'placeholder': '1-10'}),
            'duration': forms.NumberInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'Antal minuter'}),
        }

class WellnessLogForm(forms.ModelForm):
    class Meta:
        model = WellnessLog
        # Vi ber inte om spelare eller datum, det löser vi i bakgrunden
        fields = ['sleep', 'stress', 'energy', 'soreness']
        widgets = {
            'sleep': forms.NumberInput(attrs={'class': 'form-control form-control-lg', 'min': 1, 'max': 5}),
            'stress': forms.NumberInput(attrs={'class': 'form-control form-control-lg', 'min': 1, 'max': 5}),
            'energy': forms.NumberInput(attrs={'class': 'form-control form-control-lg', 'min': 1, 'max': 5}),
            'soreness': forms.NumberInput(attrs={'class': 'form-control form-control-lg', 'min': 1, 'max': 5}),
        }

class PhysicalTestForm(forms.ModelForm):
    class Meta:
        model = PhysicalTest
        fields = ['date', 'bench_press', 'squat', 'clean', 'cmj', 'yoyo_level']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'bench_press': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'kg'}),
            'squat': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'kg'}),
            'clean': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'kg'}),
            'cmj': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'cm'}),
            # step='0.1' gör att man kan skriva decimaler, t.ex. nivå 18.4
            'yoyo_level': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Nivå', 'step': '0.1'}), 
        }

class InjuryForm(forms.ModelForm):
    class Meta:
        model = Injury
        fields = ['body_part', 'date_injured', 'is_active', 'rehab_plan']
        widgets = {
            'body_part': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'T.ex. Höger fotled'}),
            'date_injured': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'rehab_plan': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Skriv in övningar och instruktioner här...'}),
        }