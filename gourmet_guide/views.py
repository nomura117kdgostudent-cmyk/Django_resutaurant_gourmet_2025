from django.shortcuts import render
from django.views import generic
from .models import Category, Shop
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied



import requests
import urllib



class IndexView(generic.ListView):
    model = Shop

class DetailView(generic.DetailView):
    template_name = 'gourmet_guide/wonderful_shop_detail.html'
    model = Shop
     # テンプレートにデータを渡すため

    def get_context_data(self, **kwargs):
            # 親クラス(DetailView)のget_context_dataを呼び出し、基本的なコンテキストを取得
            # デフォルトでは {'shop': shop_instance, 'view': self} などが含まれる
            context = super().get_context_data(**kwargs)

            shop_instance = self.get_object()
            address = shop_instance.address

            makeUrl = "https://msearch.gsi.go.jp/address-search/AddressSearch?q="
            s_quote = urllib.parse.quote(address)

            response = requests.get(makeUrl + s_quote)
            print("response", response)

            # --- 空レスポンス対策（ここが超重要） ---
            data = response.json()
            print("response.json()", data)

            if not data:
                print("No coordinates found for:", address)
                context['coordinates'] = None
                context['error_message'] = "この店舗の住所から位置情報を取得できませんでした。"
                return context
            # ----------------------------------------------

            # データが存在する場合（正常系）
            coordinates = data[0]["geometry"]["coordinates"]
            print("coordinates", coordinates)

            lat, lng = coordinates[1], coordinates[0]  # 緯度, 経度（Google形式）
            context['coordinates'] = f"{lat},{lng}"
            print("context['coordinates']", context['coordinates'])

            return context



class CreateView(LoginRequiredMixin,generic.edit.CreateView):
    model = Shop
    fields = ["name", "address", "category", "image"]
    def form_valid(self, form):
        # authorにログインしているユーザー名を代入
        form.instance.author = self.request.user
        return super(CreateView, self).form_valid(form)

class UpdateView(LoginRequiredMixin,generic.edit.UpdateView):
    model = Shop
    fields = ['name', 'address', 'category', "image"] 
    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if obj.author != self.request.user:
            raise PermissionDenied('You do not have permission to edit.')
        return super(UpdateView, self).dispatch(request, *args, **kwargs)
    
class DeleteView(LoginRequiredMixin,generic.edit.DeleteView):
    model = Shop
    # reverse_lazyの引数に表示したいページのnameを指定
    success_url = reverse_lazy('gourmet_guide:index')