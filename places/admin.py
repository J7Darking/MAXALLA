from django.contrib import admin
from .models import Booking, Choyxona, Mahalla, Resident

admin.site.register([Mahalla, Resident, Choyxona, Booking])

from .models import Announcement

admin.site.register(Announcement)

from .models import Appeal

admin.site.register(Appeal)
