from django.shortcuts import render
from .models import TelegramAlert,AlertKeyword
from django.http import JsonResponse
from django.core.mail import send_mail
from django.http import HttpResponse
from django.utils.timezone import now, timedelta
from django.db.models import Count
import csv  
import json
from django.db.models.functions import TruncDate
from json import dumps
from django.template.loader import get_template
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.utils.dateparse import parse_date
#from xhtml2pdf import pisa



# Create your views here.

@login_required(login_url='login')
def alert_list(request):
    severity = request.GET.get('severity')
    keyword_query = request.GET.get('keyword')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    alerts = TelegramAlert.objects.all()

    if severity:
        alerts = alerts.filter(severity=int(severity))

    if keyword_query:
        alerts = alerts.filter(Q(keyword__icontains=keyword_query) | Q(message_text__icontains=keyword_query))

    if start_date:
        alerts = alerts.filter(date_detected__date__gte=parse_date(start_date))
    if end_date:
        alerts = alerts.filter(date_detected__date__lte=parse_date(end_date))

    alerts = alerts.order_by('-date_detected')

    return render(request, 'alerts.html', {
        'alerts': alerts,
        'request': request,  # for keeping form values in template
    })

# def alert_list(request):
#     severity = request.GET.get('severity')
#     alerts = TelegramAlert.objects.all()

#     if severity:
#         alerts = alerts.filter(severity=int(severity))

#     alerts = alerts.order_by('-date_detected')
#     return render(request, 'alerts.html', {'alerts': alerts})


def check_for_alerts(message, sender, chat):
    message_text = message.lower()
    keywords = AlertKeyword.objects.all()

    for keyword in keywords:
        if keyword.word in message_text:
            extracted_entities = extract_entities(message)
            TelegramAlert.objects.create(
                keyword=keyword.word,
                message_text=message,
                sender_username=sender,
                telegram_id=None,  # Update if available
                chat_name=chat,
                severity=keyword.severity_score,
                entities=extracted_entities
            )

@login_required
def send_test_email(request):
    send_mail(
        subject="✅ Test Email from Django",
        message="Hello! This is a test email from your Django project.",
        from_email="mrmeetjain2004@gmail.com",  # same as EMAIL_HOST_USER
        recipient_list=["gorom626@gmail.com"],  # can be same or another
        fail_silently=False,
    )
    return HttpResponse("Test email sent successfully!")

# def dashboard(request):
#     messages = TelegramAlert.objects.all()
#     total_messages = messages.count()
#     flagged_alerts = messages.filter(is_flagged=True).count()
#     high_severity = messages.filter(severity_score__gte=4.0).count()
#     total_chats = messages.values('chat_id').distinct().count()

#     # Severity Trend (Last 30 days)
#     today = datetime.today()
#     last_30 = [today - timedelta(days=i) for i in range(29, -1, -1)]
#     severity_dates = [d.strftime('%Y-%m-%d') for d in last_30]
#     severity_counts = [messages.filter(timestamp__date=d.date(), is_flagged=True).count() for d in last_30]

#     # Top Keywords (example logic)
#     keyword_data = messages.values('message_text').filter(is_flagged=True)
#     # Replace below logic with your own keyword counter if needed
#     keywords = ['cocaine', 'mdma', 'lsd', 'weed']  # example
#     top_keywords = []
#     keyword_counts = []
#     for word in keywords:
#         count = sum(1 for m in keyword_data if word in m['message_text'].lower())
#         if count > 0:
#             top_keywords.append(word)
#             keyword_counts.append(count)

#     return render(request, 'scraper/dashboard.html', {
#         'total_messages': total_messages,
#         'flagged_alerts': flagged_alerts,
#         'high_severity': high_severity,
#         'total_chats': total_chats,
#         'severity_dates': severity_dates,
#         'severity_counts': severity_counts,
#         'top_keywords': top_keywords,
#         'keyword_counts': keyword_counts
#     })


@login_required(login_url='login')
def dashboard(request):
    total_alerts = TelegramAlert.objects.count()
    top_keywords = TelegramAlert.objects.values('keyword').annotate(count=Count('id')).order_by('-count')[:5]

    last_7_days = now() - timedelta(days=7)
    alerts_per_day = (
        TelegramAlert.objects
        .filter(date_detected__gte=last_7_days)
        .annotate(day=TruncDate('date_detected'))
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )

    chart_labels = [data['day'].strftime("%Y-%m-%d") for data in alerts_per_day]
    chart_counts = [data['count'] for data in alerts_per_day]

    # Pie Chart: Alert count by severity
    severity_counts = TelegramAlert.objects.values('severity').annotate(count=Count('id')).order_by('severity')
    severity_labels = [f"Severity {s['severity']}" for s in severity_counts]
    severity_data = [s['count'] for s in severity_counts]

    # Top chat sources
    top_chats = TelegramAlert.objects.values('chat_name').annotate(count=Count('id')).order_by('-count')[:5]

    # 30-day severity trend
    last_30_days = now() - timedelta(days=30)
    severity_trend = (
        TelegramAlert.objects
        .filter(date_detected__gte=last_30_days)
        .annotate(day=TruncDate('date_detected'))
        .values('day')
        .annotate(avg_severity=Count('severity'))  # You can use Avg() instead for smoother lines
        .order_by('day')
    )
    trend_labels = [item['day'].strftime('%Y-%m-%d') for item in severity_trend]
    trend_counts = [item['avg_severity'] for item in severity_trend]

    context = {
        'total_alerts': total_alerts,
        'top_keywords': top_keywords,
        'chart_labels': json.dumps(chart_labels),
        'chart_counts': json.dumps(chart_counts),
        'severity_labels': json.dumps(severity_labels),
        'severity_data': json.dumps(severity_data),
        'top_chats': top_chats,
        'trend_labels': json.dumps(trend_labels),
        'trend_counts': json.dumps(trend_counts),
    }

    return render(request, 'dashboard.html', context)

@login_required
def export_alerts_csv(request):
    alerts = TelegramAlert.objects.all()
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="alerts.csv"'

    writer = csv.writer(response)
    writer.writerow(['Keyword', 'Message', 'Sender', 'Telegram ID', 'Date', 'Chat'])

    for alert in alerts:
        writer.writerow([
            alert.keyword,
            alert.message_text,
            alert.sender_username,
            alert.telegram_id,
            alert.date_detected,
            alert.chat_name
        ])

    return response

#PDF download
@login_required
def download_pdf_report(request):
    alerts = TelegramAlert.objects.all().order_by('-date_detected')[:100]  # Limit for size
    total_alerts = alerts.count()
    top_keywords = TelegramAlert.objects.values('keyword').annotate(count=Count('id')).order_by('-count')[:5]

    context = {
        'alerts': alerts,
        'total_alerts': total_alerts,
        'top_keywords': top_keywords,
    }

    template_path = 'pdf_report.html'
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="alert_report.pdf"'
    template = get_template(template_path)
    html = template.render(context)

    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('PDF generation error', status=500)
    return response