package com.praxis.command;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebChromeClient;
import android.widget.Toast;

public class MainActivity extends Activity {
    private WebView webView;
    private static final String MOBILE_URL = "http://100.104.63.40:8420/mobile";
    private static final String LOCAL_URL = "http://127.0.0.1:8420/mobile";
    private static final String COCKPIT_URL = "http://100.104.63.40:8420/web/command_cockpit.html";
    private static final String ASSET_URL = "file:///android_asset/command_cockpit.html";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        webView = new WebView(this);
        setContentView(webView);

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(true);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setCacheMode(WebSettings.LOAD_DEFAULT);
        settings.setUserAgentString("PraXis-Command-Android/3.0.0");

        webView.setWebChromeClient(new WebChromeClient());
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public void onReceivedError(WebView view, int errorCode, String description, String failingUrl) {
                if (failingUrl.equals(MOBILE_URL)) {
                    view.loadUrl(COCKPIT_URL);
                } else if (failingUrl.equals(COCKPIT_URL)) {
                    view.loadUrl(LOCAL_URL);
                } else if (failingUrl.equals(LOCAL_URL)) {
                    view.loadUrl(ASSET_URL);
                } else {
                    Toast.makeText(MainActivity.this, "Connecting to PraXis...", Toast.LENGTH_SHORT).show();
                }
            }
        });

        webView.loadUrl(MOBILE_URL);
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
