from django.shortcuts import render, get_object_or_404
from .models import Player, TrainingBlock, Shot, WellnessLog, PhysicalTest, Injury
from django.shortcuts import render, redirect
from .forms import DailyLogForm
import json
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .forms import DailyLogForm, PlayerDailyLogForm, WellnessLogForm, PhysicalTestForm, InjuryForm
from django.utils import timezone
import time
from django.conf import settings
from django.shortcuts import redirect
from stravalib.client import Client

@login_required
def dashboard(request):
    if request.user.is_superuser:
        all_players = Player.objects.all().order_by('jersey_number')
        training_blocks = TrainingBlock.objects.all().order_by('start_date')
        
        # Vi skapar en lista för spelare som behöver extra koll
        at_risk_players = []
        for player in all_players:
            acwr = player.get_acwr()
            readiness = player.get_readiness_score()
            
            # Larma om Readiness är låg (under 70%) ELLER om ACWR är röd/grå
            if (readiness is not None and readiness < 70) or acwr > 1.5 or (acwr < 0.8 and acwr > 0):
                at_risk_players.append({
                    'player': player,
                    'acwr': acwr,
                    'readiness': readiness
                })
        
        context = {
            'message': 'Välkommen till Team Hub, Coach!',
            'players': all_players,
            'training_blocks': training_blocks,
            'at_risk_players': at_risk_players, # Vi skickar med risk-listan till HTML
        }
        return render(request, 'team_hub/dashboard.html', context)
    
    else:
        if hasattr(request.user, 'player'):
            return redirect('player_detail', pk=request.user.player.pk)
        else:
            return render(request, 'team_hub/dashboard.html', {'message': 'Profil saknas.'})

@login_required
def player_detail(request, pk):
    player = get_object_or_404(Player, pk=pk)
    
    # SÄKERHETSSPÄRR: Förhindra att "Kalle" går in på "Nisses" profil
    # Om du INTE är coach, och den inloggade spelaren INTE är samma som profilen du försöker se:
    if not request.user.is_superuser and request.user.player != player:
        return redirect('dashboard') # Kasta tillbaka dem!
        
    context = {
        'player': player,
    }
    return render(request, 'team_hub/player_detail.html', context)

@login_required
def add_daily_log(request):
    if request.method == "POST":
        form = DailyLogForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = DailyLogForm()
    
    return render(request, 'team_hub/add_log.html', {'form': form})


@login_required
def add_shot(request, pk):
    if request.method == 'POST':
        # Ta emot datan (koordinaterna) från Javascript
        data = json.loads(request.body)
        player = get_object_or_404(Player, pk=pk)
        
        # Spara i databasen
        Shot.objects.create(
            player=player,
            x_coordinate=data['x'],
            y_coordinate=data['y'],
            is_goal=data['is_goal'],
            shot_type='Ospecificerad' # Kan byggas ut med knappar senare
        )
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def player_add_log(request):
    # Säkerhetsspärr: Bara spelare får använda denna funktion
    if not hasattr(request.user, 'player'):
        return redirect('dashboard')

    if request.method == "POST":
        form = PlayerDailyLogForm(request.POST)
        if form.is_valid():
            # commit=False betyder: "Vänta! Spara inte till databasen riktigt än."
            daily_log = form.save(commit=False) 
            
            # Här sätter vi automatiskt inloggad spelare på loggen
            daily_log.player = request.user.player 
            
            # Nu sparar vi på riktigt!
            daily_log.save() 
            
            # Skicka tillbaka spelaren till sin profil
            return redirect('player_detail', pk=request.user.player.pk)
    else:
        # Fyll i dagens datum automatiskt så spelaren slipper
        form = PlayerDailyLogForm(initial={'date': timezone.now().date()})

    return render(request, 'team_hub/player_add_log.html', {'form': form})

@login_required
def player_add_wellness(request):
    if not hasattr(request.user, 'player'):
        return redirect('dashboard')

    today = timezone.now().date()
    player = request.user.player
    
    # Kolla om spelaren redan har fyllt i dagsformen idag
    existing_log = WellnessLog.objects.filter(player=player, date=today).first()

    if request.method == "POST":
        # Om en logg redan finns, uppdatera den. Annars skapa en ny.
        form = WellnessLogForm(request.POST, instance=existing_log)
        if form.is_valid():
            wellness_log = form.save(commit=False)
            wellness_log.player = player
            wellness_log.date = today
            wellness_log.save()
            return redirect('player_detail', pk=player.pk)
    else:
        form = WellnessLogForm(instance=existing_log)

    return render(request, 'team_hub/player_add_wellness.html', {'form': form})

@login_required
def add_physical_test(request, pk):
    # Bara coachen får använda den här vyn!
    if not request.user.is_superuser:
        return redirect('dashboard')

    player = get_object_or_404(Player, pk=pk)

    if request.method == "POST":
        form = PhysicalTestForm(request.POST)
        if form.is_valid():
            test = form.save(commit=False)
            test.player = player
            test.save()
            return redirect('player_detail', pk=player.pk)
    else:
        form = PhysicalTestForm(initial={'date': timezone.now().date()})

    return render(request, 'team_hub/add_physical_test.html', {'form': form, 'player': player})

@login_required
def add_injury(request, pk):
    # Bara coachen (eller fysion) får använda denna!
    if not request.user.is_superuser:
        return redirect('dashboard')

    player = get_object_or_404(Player, pk=pk)

    if request.method == "POST":
        form = InjuryForm(request.POST)
        if form.is_valid():
            injury = form.save(commit=False)
            injury.player = player
            injury.save()
            return redirect('player_detail', pk=player.pk)
    else:
        form = InjuryForm(initial={'date_injured': timezone.now().date()})

    return render(request, 'team_hub/add_injury.html', {'form': form, 'player': player})

@login_required
def scouting_dashboard(request):
    opponents = Opponent.objects.all().prefetch_related('reports')
    return render(request, 'team_hub/scouting_dashboard.html', {'opponents': opponents})
