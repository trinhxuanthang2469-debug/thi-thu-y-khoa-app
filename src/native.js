// Phần gắn với máy (Capacitor): nút Back của Android, quảng cáo banner AdMob (Android và iOS), xin quyền theo dõi trên iOS.
// Đóng gói bằng: npm run native  ->  www/assets/native.js
import { Capacitor } from '@capacitor/core';
import { App } from '@capacitor/app';
import { AdMob, AdmobConsentStatus, BannerAdSize, BannerAdPosition, BannerAdPluginEvents } from '@capacitor-community/admob';
import ADS from './ads.json';

const HOME = ['', '#', '#trang-chu'];
const IOS = Capacitor.getPlatform() === 'ios';

function backButton() {
  App.addListener('backButton', ({ canGoBack }) => {
    if (HOME.includes(location.hash)) { App.exitApp(); return; }
    if (canGoBack) history.back(); else location.hash = '#trang-chu';
  });
}

function reserve(h) {
  // Chừa chỗ cho banner để quảng cáo không che nội dung hay nút bấm
  document.documentElement.style.setProperty('--ad-h', Math.max(0, Math.round(h || 0)) + 'px');
}

let VER = '';
function adlog(st, err) {
  // Ghi trạng thái quảng cáo về máy chủ để kiểm tra quảng cáo có chạy trên máy thật (không gửi dữ liệu cá nhân)
  try {
    const e = err || {};
    fetch(String(window.TTYK_API || '').replace(/\/$/, '') + '/api/adlog', {
      method: 'POST', credentials: 'omit',
      headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'ttyk' },
      body: JSON.stringify({ p: Capacitor.getPlatform(), v: VER, st, c: e.code != null ? String(e.code) : '', m: String(e.message || e.errorMessage || e || '').slice(0, 160) }),
    }).catch(() => {});
  } catch (x) {}
}

async function ads() {
  try { VER = (await App.getInfo()).build || ''; } catch (e) {}
  // Bước hỏi ý kiến (UMP): lỗi thì vẫn tiếp tục xin quảng cáo (Việt Nam không thuộc vùng bắt buộc GDPR)
  try {
    let consent = await AdMob.requestConsentInfo();
    if (consent.isConsentFormAvailable && consent.status === AdmobConsentStatus.REQUIRED) consent = await AdMob.showConsentForm();
    adlog('consent_' + String(consent.status || '').toLowerCase());
    if (consent.canRequestAds === false && consent.status === AdmobConsentStatus.REQUIRED) { adlog('consent_block'); return; }
  } catch (e) {
    adlog('consent_err', e);
  }
  try {
    // Không xin quyền theo dõi (ATT) trên iOS: quảng cáo hiển thị dạng không cá nhân hoá.
    await AdMob.initialize();
    adlog('init_ok');
    let shown = false;
    AdMob.addListener(BannerAdPluginEvents.SizeChanged, info => reserve(info && info.height));
    AdMob.addListener(BannerAdPluginEvents.Loaded, () => { if (!shown) { shown = true; adlog('loaded'); } });
    AdMob.addListener(BannerAdPluginEvents.FailedToLoad, e => { reserve(0); adlog('failed', e); });
    await AdMob.showBanner({
      adId: IOS ? ADS.iosBanner : ADS.androidBanner,
      adSize: BannerAdSize.ADAPTIVE_BANNER,
      position: BannerAdPosition.BOTTOM_CENTER,
      margin: 0,
      isTesting: ADS.testing === true,
    });
    adlog('show_called');
  } catch (e) {
    reserve(0); // không có quảng cáo thì ứng dụng vẫn dùng bình thường
    adlog('ads_err', e);
  }
}

if (Capacitor.isNativePlatform()) {
  if (!IOS) backButton();
  const start = () => setTimeout(ads, 1500);
  if (document.readyState === 'complete') start(); else window.addEventListener('load', start);
}
