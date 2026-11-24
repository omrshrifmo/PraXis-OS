package com.praxis.command;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.net.http.SslError;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.util.Log;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.SslErrorHandler;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends Activity {
    private static final String TAG = "PraXisCommand";
    private static final String PREFS_NAME = "praxis_prefs";
    private static final String KEY_SERVER_URL = "server_url";
    private static final String KEY_SESSION_TOKEN = "session_token";
    private static final String DEFAULT_SERVER_URL = "http://192.168.1.31:8420";
    private static final String ASSET_FALLBACK_URL = "file:///android_asset/mobile.html";
    private static final long LOAD_TIMEOUT_MS = 6000;

    private FrameLayout rootContainer;
    private WebView webView;
    private LinearLayout pairingView;
    private EditText urlInput;
    private EditText pinInput;
    private TextView errorText;
    private ProgressBar progressBar;
    private Button connectButton;
    private SharedPreferences prefs;
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private final ExecutorService executor = Executors.newSingleThreadExecutor();
    private boolean pageLoadedSuccessfully = false;
    private Runnable timeoutRunnable;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        prefs = getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE);

        rootContainer = new FrameLayout(this);
        rootContainer.setBackgroundColor(Color.parseColor("#060606"));
        setContentView(rootContainer);

        initWebView();
        initPairingView();

        rootContainer.addView(webView, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        rootContainer.addView(pairingView, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        String savedUrl = prefs.getString(KEY_SERVER_URL, null);
        String savedToken = prefs.getString(KEY_SESSION_TOKEN, null);

        if (savedUrl != null && !savedUrl.trim().isEmpty()) {
            loadServerUrl(savedUrl, savedToken);
        } else {
            showPairingScreen(null);
        }
    }

    private void initWebView() {
        webView = new WebView(this);
        webView.setBackgroundColor(Color.parseColor("#060606"));

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(true);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setCacheMode(WebSettings.LOAD_DEFAULT);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);
        settings.setUserAgentString("PraXis-Command-Android/4.0.0");

        webView.setWebChromeClient(new WebChromeClient());
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                cancelLoadTimeout();
                if (!url.startsWith("file://") && !pageLoadedSuccessfully) {
                    pageLoadedSuccessfully = true;
                    showWebView();
                }
            }

            @Override
            public void onReceivedError(WebView view, int errorCode, String description, String failingUrl) {
                super.onReceivedError(view, errorCode, description, failingUrl);
                Log.e(TAG, "WebView error: " + errorCode + " - " + description + " on " + failingUrl);
                handleConnectionFailure("Unable to connect to: " + failingUrl + " (" + description + ")");
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                super.onReceivedError(view, request, error);
                if (request.isForMainFrame()) {
                    Log.e(TAG, "Main frame error on " + request.getUrl());
                    handleConnectionFailure("Failed to connect to PraXis server.");
                }
            }

            @Override
            public void onReceivedHttpError(WebView view, WebResourceRequest request, WebResourceResponse errorResponse) {
                super.onReceivedHttpError(view, request, errorResponse);
                if (request.isForMainFrame()) {
                    Log.e(TAG, "HTTP error: " + errorResponse.getStatusCode());
                    handleConnectionFailure("Server returned HTTP " + errorResponse.getStatusCode());
                }
            }

            @Override
            public void onReceivedSslError(WebView view, SslErrorHandler handler, SslError error) {
                // Allow Tailscale / internal LAN certificates if user trusts them
                handler.proceed();
            }
        });
    }

    private void initPairingView() {
        pairingView = new LinearLayout(this);
        pairingView.setOrientation(LinearLayout.VERTICAL);
        pairingView.setBackgroundColor(Color.parseColor("#060606"));
        pairingView.setPadding(48, 64, 48, 48);
        pairingView.setGravity(Gravity.CENTER_HORIZONTAL);

        ScrollView scrollView = new ScrollView(this);
        LinearLayout inner = new LinearLayout(this);
        inner.setOrientation(LinearLayout.VERTICAL);
        inner.setGravity(Gravity.CENTER_HORIZONTAL);

        // Header Title (Onyx Command Cockpit)
        TextView title = new TextView(this);
        title.setText("PraXis OS — Connect Companion");
        title.setTextSize(22);
        title.setTextColor(Color.parseColor("#F8F7FA"));
        title.setTypeface(Typeface.DEFAULT_BOLD);
        title.setGravity(Gravity.CENTER);
        inner.addView(title);

        TextView subtitle = new TextView(this);
        subtitle.setText("Enter your PraXis Command server URL and the 6-digit PIN from desktop (Pair Phone).");
        subtitle.setTextSize(14);
        subtitle.setTextColor(Color.parseColor("#9E9CA6"));
        subtitle.setGravity(Gravity.CENTER);
        subtitle.setPadding(0, 16, 0, 40);
        inner.addView(subtitle);

        // Server URL Label & Field
        TextView urlLabel = new TextView(this);
        urlLabel.setText("Server URL (LAN or Tailscale HTTPS)");
        urlLabel.setTextSize(13);
        urlLabel.setTextColor(Color.parseColor("#F8F7FA"));
        urlLabel.setTypeface(Typeface.DEFAULT_BOLD);
        inner.addView(urlLabel);

        urlInput = new EditText(this);
        urlInput.setHint(DEFAULT_SERVER_URL);
        urlInput.setText(prefs.getString(KEY_SERVER_URL, DEFAULT_SERVER_URL));
        urlInput.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        urlInput.setTextColor(Color.parseColor("#F8F7FA"));
        urlInput.setHintTextColor(Color.parseColor("#6F6D78"));
        urlInput.setBackgroundColor(Color.parseColor("#111114"));
        urlInput.setPadding(32, 32, 32, 32);
        LinearLayout.LayoutParams urlParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        urlParams.setMargins(0, 12, 0, 28);
        urlInput.setLayoutParams(urlParams);
        inner.addView(urlInput);

        // 6-Digit PIN Label & Field
        TextView pinLabel = new TextView(this);
        pinLabel.setText("6-Digit Pairing PIN");
        pinLabel.setTextSize(13);
        pinLabel.setTextColor(Color.parseColor("#F8F7FA"));
        pinLabel.setTypeface(Typeface.DEFAULT_BOLD);
        inner.addView(pinLabel);

        pinInput = new EditText(this);
        pinInput.setHint("e.g. 809144");
        pinInput.setInputType(InputType.TYPE_CLASS_NUMBER);
        pinInput.setTextColor(Color.parseColor("#F8F7FA"));
        pinInput.setHintTextColor(Color.parseColor("#6F6D78"));
        pinInput.setBackgroundColor(Color.parseColor("#111114"));
        pinInput.setPadding(32, 32, 32, 32);
        LinearLayout.LayoutParams pinParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        pinParams.setMargins(0, 12, 0, 24);
        pinInput.setLayoutParams(pinParams);
        inner.addView(pinInput);

        // Error message text
        errorText = new TextView(this);
        errorText.setTextColor(Color.parseColor("#FF5C5C"));
        errorText.setTextSize(13);
        errorText.setVisibility(View.GONE);
        errorText.setPadding(0, 0, 0, 16);
        inner.addView(errorText);

        // Progress spinner
        progressBar = new ProgressBar(this);
        progressBar.setVisibility(View.GONE);
        inner.addView(progressBar);

        // Connect Button (Plasma Violet Primary)
        connectButton = new Button(this);
        connectButton.setText("Connect & Pair");
        connectButton.setBackgroundColor(Color.parseColor("#9D79FF"));
        connectButton.setTextColor(Color.parseColor("#060606"));
        connectButton.setTypeface(Typeface.DEFAULT_BOLD);
        connectButton.setPadding(32, 28, 32, 28);
        LinearLayout.LayoutParams btnParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        btnParams.setMargins(0, 8, 0, 20);
        connectButton.setLayoutParams(btnParams);
        connectButton.setOnClickListener(v -> performPairing());
        inner.addView(connectButton);

        // Offline mode button
        Button offlineBtn = new Button(this);
        offlineBtn.setText("Open Offline Fallback");
        offlineBtn.setBackgroundColor(Color.parseColor("#1A191B"));
        offlineBtn.setTextColor(Color.parseColor("#F8F7FA"));
        LinearLayout.LayoutParams offParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        offParams.setMargins(0, 0, 0, 16);
        offlineBtn.setLayoutParams(offParams);
        offlineBtn.setOnClickListener(v -> {
            cancelLoadTimeout();
            showWebView();
            webView.loadUrl(ASSET_FALLBACK_URL);
        });
        inner.addView(offlineBtn);

        scrollView.addView(inner);
        pairingView.addView(scrollView);
    }

    private void performPairing() {
        final String rawUrl = urlInput.getText().toString().trim();
        final String pin = pinInput.getText().toString().trim();

        if (rawUrl.isEmpty()) {
            showError("Please enter a valid Server URL.");
            return;
        }
        if (pin.isEmpty() || pin.length() != 6) {
            showError("Please enter the 6-digit PIN from PraXis Desktop.");
            return;
        }

        final String cleanUrl = rawUrl.endsWith("/") ? rawUrl.substring(0, rawUrl.length() - 1) : rawUrl;

        errorText.setVisibility(View.GONE);
        progressBar.setVisibility(View.VISIBLE);
        connectButton.setEnabled(false);

        executor.execute(() -> {
            try {
                URL verifyUrl = new URL(cleanUrl + "/api/pair/verify");
                HttpURLConnection conn = (HttpURLConnection) verifyUrl.openConnection();
                conn.setRequestMethod("POST");
                conn.setRequestProperty("Content-Type", "application/json");
                conn.setConnectTimeout(5000);
                conn.setReadTimeout(5000);
                conn.setDoOutput(true);

                JSONObject payload = new JSONObject();
                payload.put("pin", pin);
                payload.put("device_name", "Android Mobile (" + android.os.Build.MODEL + ")");

                try (OutputStream os = conn.getOutputStream()) {
                    os.write(payload.toString().getBytes(StandardCharsets.UTF_8));
                }

                int code = conn.getResponseCode();
                if (code == 200) {
                    StringBuilder sb = new StringBuilder();
                    try (BufferedReader reader = new BufferedReader(new InputStreamReader(conn.getInputStream()))) {
                        String line;
                        while ((line = reader.readLine()) != null) {
                            sb.append(line);
                        }
                    }
                    JSONObject res = new JSONObject(sb.toString());
                    String token = res.optString("token", "");

                    prefs.edit()
                            .putString(KEY_SERVER_URL, cleanUrl)
                            .putString(KEY_SESSION_TOKEN, token)
                            .apply();

                    mainHandler.post(() -> {
                        progressBar.setVisibility(View.GONE);
                        connectButton.setEnabled(true);
                        Toast.makeText(MainActivity.this, "Paired successfully with PraXis!", Toast.LENGTH_SHORT).show();
                        loadServerUrl(cleanUrl, token);
                    });
                } else {
                    String msg = "Pairing failed (HTTP " + code + "). Please verify PIN.";
                    mainHandler.post(() -> {
                        progressBar.setVisibility(View.GONE);
                        connectButton.setEnabled(true);
                        showError(msg);
                    });
                }
            } catch (Exception e) {
                Log.e(TAG, "Pairing network error", e);
                mainHandler.post(() -> {
                    progressBar.setVisibility(View.GONE);
                    connectButton.setEnabled(true);
                    showError("Connection failed: " + e.getMessage());
                });
            }
        });
    }

    private void loadServerUrl(String serverUrl, String token) {
        String targetUrl = serverUrl + "/mobile";
        if (token != null && !token.isEmpty()) {
            targetUrl += "?token=" + token;
        }
        pageLoadedSuccessfully = false;
        startLoadTimeout(serverUrl);
        webView.loadUrl(targetUrl);
    }

    private void startLoadTimeout(String attemptedUrl) {
        cancelLoadTimeout();
        timeoutRunnable = () -> {
            if (!pageLoadedSuccessfully) {
                Log.w(TAG, "Load timeout reached for " + attemptedUrl);
                handleConnectionFailure("Server at " + attemptedUrl + " did not respond within 6 seconds.");
            }
        };
        mainHandler.postDelayed(timeoutRunnable, LOAD_TIMEOUT_MS);
    }

    private void cancelLoadTimeout() {
        if (timeoutRunnable != null) {
            mainHandler.removeCallbacks(timeoutRunnable);
            timeoutRunnable = null;
        }
    }

    private void handleConnectionFailure(String message) {
        cancelLoadTimeout();
        mainHandler.post(() -> showPairingScreen(message));
    }

    private void showPairingScreen(String error) {
        webView.setVisibility(View.GONE);
        pairingView.setVisibility(View.VISIBLE);
        if (error != null) {
            showError(error);
        }
    }

    private void showWebView() {
        pairingView.setVisibility(View.GONE);
        webView.setVisibility(View.VISIBLE);
    }

    private void showError(String msg) {
        errorText.setText(msg);
        errorText.setVisibility(View.VISIBLE);
    }

    @Override
    public void onBackPressed() {
        if (pairingView.getVisibility() == View.VISIBLE && pageLoadedSuccessfully) {
            showWebView();
        } else if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
