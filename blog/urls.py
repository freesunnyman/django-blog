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
    path("chat/api", views.chat_api, name="chat_api"),
]

