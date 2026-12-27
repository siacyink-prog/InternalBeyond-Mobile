package xyz.sylviacc.ib;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.DownloadManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.SystemClock;
import android.view.ViewGroup;
import android.webkit.CookieManager;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.GeolocationPermissions;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

public class MainActivity extends Activity {

    private static final String START_URL = "https://ib.sylviacc.xyz/";
    private static final String IB_HOST = "ib.sylviacc.xyz";
    private static final int REQ_FILE = 1001;
    private static final int REQ_PERMS = 1002;
    private static final String CHANNEL_ID = "ib-messages";

    private WebView webView;
    private ValueCallback<Uri[]> fileCallback;
    private PermissionRequest pendingPermRequest;
    private GeolocationPermissions.Callback pendingGeoCallback;
    private String pendingGeoOrigin;
    private static final int REQ_GEO = 43;
    private long lastBackAt = 0;
    private int notifSeq = 0;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        createNotificationChannel();
        requestRuntimePermissions();

        webView = new WebView(this);
        webView.setLayoutParams(new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        setContentView(webView);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setGeolocationEnabled(true);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setUserAgentString(s.getUserAgentString() + " IBApp/1.0");

        CookieManager.getInstance().setAcceptCookie(true);
        CookieManager.getInstance().setAcceptThirdPartyCookies(webView, true);

        webView.addJavascriptInterface(new NativeBridge(), "IbNative");

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri url = request.getUrl();
                String scheme = url.getScheme();
                if ("http".equals(scheme) || "https".equals(scheme)) {
                    if (IB_HOST.equals(url.getHost())) return false;
                    openExternal(url);
                    return true;
                }
                openExternal(url);
                return true;
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                view.evaluateJavascript(NOTIFICATION_SHIM, null);
                view.evaluateJavascript(MIC_SHIM, null);
            }
        });

        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback,
                                             FileChooserParams params) {
                if (fileCallback != null) fileCallback.onReceiveValue(null);
                fileCallback = callback;
                // Build the picker intent manually: createIntent() maps ".md"
                // to text/markdown, but Android often reports .md files as
                // application/octet-stream, so DocumentsUI greys them out.
                // Keep extension-derived types, and when the page asked for
                // extensions, also allow text/* + octet-stream so unknown-
                // MIME files stay selectable; the page validates content.
                Intent intent;
                try {
                    String[] accepts = params.getAcceptTypes();
                    java.util.LinkedHashSet<String> mimes = new java.util.LinkedHashSet<>();
                    boolean hasExt = false;
                    if (accepts != null) {
                        for (String tok : accepts) {
                            if (tok == null) continue;
                            tok = tok.trim().toLowerCase(java.util.Locale.ROOT);
                            if (tok.isEmpty()) continue;
                            if (tok.startsWith(".")) {
                                hasExt = true;
                                String mt = android.webkit.MimeTypeMap.getSingleton()
                                        .getMimeTypeFromExtension(tok.substring(1));
                                if (mt != null) mimes.add(mt);
                            } else if (tok.contains("/")) {
                                mimes.add(tok);
                            }
                        }
                    }
                    if (!hasExt) {
                        // Pure media inputs (image/*, video/*): keep the system
                        // photo-picker path so picking photos still opens the
                        // album UI instead of a file list.
                        intent = params.createIntent();
                    } else {
                        mimes.add("text/*");
                        mimes.add("application/octet-stream");
                        intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                        intent.addCategory(Intent.CATEGORY_OPENABLE);
                        intent.setType("*/*");
                        if (!mimes.isEmpty()) {
                            intent.putExtra(Intent.EXTRA_MIME_TYPES,
                                    mimes.toArray(new String[0]));
                        }
                    }
                } catch (Exception e) {
                    intent = params.createIntent();
                }
                intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, params.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE);
                try {
                    startActivityForResult(Intent.createChooser(intent, "选择文件"), REQ_FILE);
                } catch (Exception e) {
                    fileCallback = null;
                    return false;
                }
                return true;
            }

            @Override
            public void onGeolocationPermissionsShowPrompt(String origin,
                    GeolocationPermissions.Callback callback) {
                // IB's 读取定位/天气调取走 navigator.geolocation；WebView 默认不
                // 处理这个回调就会直接失败。仅对 IB 域名放行，并先要系统定位权限。
                String host = "";
                try { host = Uri.parse(origin).getHost(); } catch (Exception e) { }
                if (!IB_HOST.equals(host)) {
                    callback.invoke(origin, false, false);
                    return;
                }
                if (checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)
                        == PackageManager.PERMISSION_GRANTED
                        || checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)
                        == PackageManager.PERMISSION_GRANTED) {
                    callback.invoke(origin, true, false);
                    return;
                }
                pendingGeoCallback = callback;
                pendingGeoOrigin = origin;
                requestPermissions(new String[]{
                        Manifest.permission.ACCESS_FINE_LOCATION,
                        Manifest.permission.ACCESS_COARSE_LOCATION}, REQ_GEO);
            }

            @Override
            public void onPermissionRequest(PermissionRequest request) {
                runOnUiThread(() -> {
                    String origin = request.getOrigin() != null ? request.getOrigin().getHost() : "";
                    if (!IB_HOST.equals(origin)) {
                        request.deny();
                        return;
                    }
                    boolean wantAudio = false;
                    for (String r : request.getResources()) {
                        if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)) wantAudio = true;
                    }
                    if (wantAudio && checkSelfPermission(Manifest.permission.RECORD_AUDIO)
                            != PackageManager.PERMISSION_GRANTED) {
                        pendingPermRequest = request;
                        requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, REQ_PERMS);
                        return;
                    }
                    grantPermitted(request);
                });
            }
        });

        webView.setDownloadListener((url, userAgent, contentDisposition, mimeType, contentLength) -> {
            try {
                DownloadManager.Request req = new DownloadManager.Request(Uri.parse(url));
                req.setMimeType(mimeType);
                req.addRequestHeader("User-Agent", userAgent);
                req.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
                req.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS,
                        Uri.parse(url).getLastPathSegment());
                DownloadManager dm = (DownloadManager) getSystemService(DOWNLOAD_SERVICE);
                if (dm != null) dm.enqueue(req);
                Toast.makeText(this, "开始下载", Toast.LENGTH_SHORT).show();
            } catch (Exception e) {
                openExternal(Uri.parse(url));
            }
        });

        if (savedInstanceState == null) {
            webView.loadUrl(START_URL);
        } else {
            webView.restoreState(savedInstanceState);
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
            return;
        }
        long now = SystemClock.elapsedRealtime();
        if (now - lastBackAt < 2000) {
            finish();
        } else {
            lastBackAt = now;
            Toast.makeText(this, "再按一次退出 IB", Toast.LENGTH_SHORT).show();
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        webView.saveState(outState);
    }

    @Override
    protected void onPause() {
        CookieManager.getInstance().flush();
        super.onPause();
    }

    private void grantPermitted(PermissionRequest request) {
        java.util.List<String> grant = new java.util.ArrayList<>();
        for (String r : request.getResources()) {
            if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)) {
                if (checkSelfPermission(Manifest.permission.RECORD_AUDIO)
                        == PackageManager.PERMISSION_GRANTED) grant.add(r);
            } else if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(r)) {
                if (checkSelfPermission(Manifest.permission.CAMERA)
                        == PackageManager.PERMISSION_GRANTED) grant.add(r);
            } else {
                grant.add(r);
            }
        }
        if (grant.isEmpty()) request.deny();
        else request.grant(grant.toArray(new String[0]));
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_PERMS && pendingPermRequest != null) {
            PermissionRequest req = pendingPermRequest;
            pendingPermRequest = null;
            grantPermitted(req);
        }
        if (requestCode == REQ_GEO && pendingGeoCallback != null) {
            boolean granted = checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)
                    == PackageManager.PERMISSION_GRANTED
                    || checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)
                    == PackageManager.PERMISSION_GRANTED;
            pendingGeoCallback.invoke(pendingGeoOrigin, granted, false);
            pendingGeoCallback = null;
            pendingGeoOrigin = null;
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_FILE) {
            Uri[] results = null;
            if (resultCode == Activity.RESULT_OK && data != null) {
                if (data.getClipData() != null) {
                    int n = data.getClipData().getItemCount();
                    results = new Uri[n];
                    for (int i = 0; i < n; i++) results[i] = data.getClipData().getItemAt(i).getUri();
                } else if (data.getData() != null) {
                    results = new Uri[]{data.getData()};
                }
            }
            if (fileCallback != null) {
                fileCallback.onReceiveValue(results);
                fileCallback = null;
            }
        }
    }

    private void openExternal(Uri url) {
        try {
            Intent intent = new Intent(Intent.ACTION_VIEW, url);
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(intent);
        } catch (Exception ignored) {
        }
    }

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationManager nm = getSystemService(NotificationManager.class);
            if (nm != null && nm.getNotificationChannel(CHANNEL_ID) == null) {
                NotificationChannel ch = new NotificationChannel(
                        CHANNEL_ID, "IB 消息", NotificationManager.IMPORTANCE_DEFAULT);
                ch.setDescription("闻舟的主动消息与提醒");
                nm.createNotificationChannel(ch);
            }
        }
    }

    private void requestRuntimePermissions() {
        java.util.List<String> need = new java.util.ArrayList<>();
        if (Build.VERSION.SDK_INT >= 33 &&
                checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)
                        != PackageManager.PERMISSION_GRANTED) {
            need.add(Manifest.permission.POST_NOTIFICATIONS);
        }
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO)
                != PackageManager.PERMISSION_GRANTED) {
            need.add(Manifest.permission.RECORD_AUDIO);
        }
        if (!need.isEmpty()) {
            requestPermissions(need.toArray(new String[0]), REQ_PERMS);
        }
    }

    public class NativeBridge {
        @JavascriptInterface
        public void setBars(String hex, boolean lightIcons) {
            runOnUiThread(() -> {
                try {
                    int color = android.graphics.Color.parseColor(hex);
                    android.view.Window w = getWindow();
                    w.setStatusBarColor(color);
                    w.setNavigationBarColor(color);
                    int flags = w.getDecorView().getSystemUiVisibility();
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                        if (lightIcons) flags |= android.view.View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
                        else flags &= ~android.view.View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
                    }
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                        if (lightIcons) flags |= android.view.View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
                        else flags &= ~android.view.View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
                    }
                    w.getDecorView().setSystemUiVisibility(flags);
                } catch (Exception ignored) {
                }
            });
        }

        @JavascriptInterface
        public void micError(String msg) {
            runOnUiThread(() -> Toast.makeText(MainActivity.this,
                    "麦克风错误：" + msg, Toast.LENGTH_LONG).show());
        }

        @JavascriptInterface
        public void notify(String title, String body) {
            runOnUiThread(() -> {
                NotificationManager nm = getSystemService(NotificationManager.class);
                if (nm == null) return;
                Intent intent = new Intent(MainActivity.this, MainActivity.class);
                intent.setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP);
                PendingIntent pi = PendingIntent.getActivity(
                        MainActivity.this, 0, intent,
                        PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
                Notification.Builder b = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                        ? new Notification.Builder(MainActivity.this, CHANNEL_ID)
                        : new Notification.Builder(MainActivity.this);
                Notification n = b
                        .setSmallIcon(android.R.drawable.ic_dialog_email)
                        .setContentTitle(title != null && !title.isEmpty() ? title : "IB")
                        .setContentText(body != null ? body : "")
                        .setStyle(new Notification.BigTextStyle().bigText(body != null ? body : ""))
                        .setAutoCancel(true)
                        .setContentIntent(pi)
                        .build();
                try {
                    nm.notify(++notifSeq, n);
                } catch (SecurityException ignored) {
                }
            });
        }
    }

    private static final String MIC_SHIM =
            "(function(){try{" +
            "if(window.__ibMicShim)return;window.__ibMicShim=true;" +
            "if(navigator.mediaDevices&&navigator.mediaDevices.getUserMedia){" +
            "var orig=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);" +
            "navigator.mediaDevices.getUserMedia=function(c){" +
            "return orig(c).catch(function(e){" +
            "try{IbNative.micError(String((e&&e.name)||'Error')+': '+String((e&&e.message)||''));}catch(_){}" +
            "throw e;});};}" +
            "}catch(e){}})();";

    private static final String NOTIFICATION_SHIM =
            "(function(){try{" +
            "if(window.__ibNotifShim)return;window.__ibNotifShim=true;" +
            "function send(t,o){try{IbNative.notify(String(t||'IB'),String((o&&o.body)||''));}catch(e){}}" +
            "if(!('Notification' in window)||typeof Notification!=='function'){" +
            "var N=function(t,o){send(t,o);};N.permission='granted';" +
            "N.requestPermission=function(){return Promise.resolve('granted');};" +
            "window.Notification=N;}" +
            "if('serviceWorker' in navigator&&navigator.serviceWorker&&navigator.serviceWorker.ready){" +
            "navigator.serviceWorker.ready.then(function(r){" +
            "if(r&&r.showNotification){var orig=r.showNotification.bind(r);" +
            "r.showNotification=function(t,o){send(t,o);return Promise.resolve();};}}).catch(function(){});}" +
            "}catch(e){}})();";
}
