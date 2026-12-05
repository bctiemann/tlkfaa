from django.http import HttpResponse
from django.test import RequestFactory, TestCase
from django.views import View

from fanart.views import RatelimitMixin


class LimitedView(RatelimitMixin, View):
    ratelimit_rate = '2/m'
    ratelimit_method = 'GET'

    def get(self, request):
        return HttpResponse('limited' if request.limited else 'ok')


class OtherLimitedView(LimitedView):
    pass


class BlockingView(LimitedView):
    ratelimit_block = True


class RatelimitMixinTests(TestCase):

    def get(self, view_class, ip='10.1.1.1'):
        request = RequestFactory().get('/', REMOTE_ADDR=ip)
        return view_class.as_view()(request)

    def test_over_limit_flags_request_but_does_not_block_by_default(self):
        bodies = [self.get(LimitedView).content for _ in range(3)]
        self.assertEqual(bodies, [b'ok', b'ok', b'limited'])

    def test_limit_is_per_ip(self):
        for _ in range(3):
            self.get(LimitedView, ip='10.1.1.1')
        self.assertEqual(self.get(LimitedView, ip='10.2.2.2').content, b'ok')

    def test_each_view_class_has_its_own_counter(self):
        for _ in range(3):
            self.get(LimitedView)
        self.assertEqual(self.get(OtherLimitedView).content, b'ok')

    def test_block_true_rejects_over_limit_requests(self):
        from django_ratelimit.exceptions import Ratelimited

        self.get(BlockingView)
        self.get(BlockingView)
        with self.assertRaises(Ratelimited):
            self.get(BlockingView)
