
from django.contrib import admin
from .models import GestureLog


@admin.register(GestureLog)
class GestureLogAdmin(admin.ModelAdmin):
    list_display  = ["gesture", "action", "status", "timestamp"]
    list_filter   = ["status", "gesture"]
    search_fields = ["gesture", "action"]
    readonly_fields = ["timestamp"]
