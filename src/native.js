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

async function ads() {
  try {
    let consent = await AdMob.requestConsentInfo();
    if (consent.isConsentFormAvailable && consent.status === AdmobConsentStatus.REQUIRED) consent = await AdMob.showConsentForm();
    if (!consent.canRequestAds) return;
    if (IOS) { try { const t = await AdMob.trackingAuthorizationStatus(); if (t && t.status === 'notDetermined') await AdMob.requestTrackingAuthorization(); } catch (e) { /* từ chối hay lỗi thì vẫn hiện quảng cáo không cá nhân hoá */ } }
    await AdMob.initialize();
    AdMob.addListener(BannerAdPluginEvents.SizeChanged, info => reserve(info && info.height));
    AdMob.addListener(BannerAdPluginEvents.FailedToLoad, () => reserve(0));
    await AdMob.showBanner({
      adId: IOS ? ADS.iosBanner : ADS.androidBanner,
      adSize: BannerAdSize.ADAPTIVE_BANNER,
      position: BannerAdPosition.BOTTOM_CENTER,
      margin: 0,
      isTesting: ADS.testing === true,
    });
  } catch (e) {
    reserve(0); // không có quảng cáo thì ứng dụng vẫn dùng bình thường
  }
}

if (Capacitor.isNativePlatform()) {
  if (!IOS) backButton();
  const start = () => setTimeout(ads, 1500);
  if (document.readyState === 'complete') start(); else window.addEventListener('load', start);
}
