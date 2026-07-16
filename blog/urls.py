from django.urls import path

from . import views

app_name = "blog"

urlpatterns = [
    path("", views.PostListView.as_view(), name="post_list"),
    path("p/<slug:slug>/", views.PostDetailView.as_view(), name="post_detail"),
    path("c/<slug:slug>/", views.CategoryDetailView.as_view(), name="category_detail"),
    # 脚本编辑器
    path("scripts/", views.script_editor, name="script_list"),
    path("scripts/edit/", views.script_editor, name="script_new"),
    path("scripts/edit/<slug:slug>/", views.script_editor, name="script_edit"),
    path("api/scripts/save/", views.save_script, name="script_save"),
    path("api/scripts/load/<slug:slug>/", views.load_script, name="script_load"),
    path("api/scripts/delete/", views.delete_script, name="script_delete"),
    # 聊天
    path("chat/", views.chat_page, name="chat_page"),
    path("chat/<str:session_id>/", views.chat_page, name="chat_page_with_session"),
    path("chat/api", views.chat_api, name="chat_api"),
    path("chat/api/providers", views.providers_api, name="providers_api"),
    path("chat/api/sessions", views.chat_sessions_api, name="chat_sessions_api"),
    path("chat/api/history/<str:session_id>/", views.chat_history_api, name="chat_history_api"),
    path("chat/api/delete-session", views.chat_delete_session_api, name="chat_delete_session_api"),
    # 万年历
    path("calendar/", views.calendar_page, name="calendar_page"),
    path("calendar/api/convert", views.calendar_convert_api, name="calendar_convert_api"),
    path("calendar.ics", views.calendar_ics, name="calendar_ics"),
]

