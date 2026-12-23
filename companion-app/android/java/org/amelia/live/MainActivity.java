package org.amelia.live;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.OutputStream;

public class MainActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net";
    private static final int SAVE = 1;
    private WebView web;
    private String pending;

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        web = new WebView(this);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        web.setWebChromeClient(new WebChromeClient()); // needed for confirm()
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                Uri url = request.getUrl();
                if (!HOST.equals(url.getHost())) return null;
                String name = url.getPath().replaceFirst("^/", "");
                String type = name.endsWith(".js") ? "text/javascript" : name.endsWith(".css") ? "text/css" : "text/html";
                try {
                    return new WebResourceResponse(type, "UTF-8", getAssets().open(name));
                } catch (IOException e) {
                    return new WebResourceResponse("text/plain", "UTF-8", new ByteArrayInputStream(new byte[0]));
                }
            }
            // No @Override: this form arrived in API 24, after the android.jar used to build.
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return !HOST.equals(request.getUrl().getHost()); // the app never navigates elsewhere
            }
        });
        web.addJavascriptInterface(new Bridge(), "AmeliaAndroid");
        setContentView(web);
        web.loadUrl("https://" + HOST + "/index.html");
    }

    public class Bridge {
        @JavascriptInterface public void save(final String name, final String content) {
            runOnUiThread(new Runnable() {
                public void run() {
                    pending = content;
                    Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
                    intent.addCategory(Intent.CATEGORY_OPENABLE);
                    intent.setType("application/json");
                    intent.putExtra(Intent.EXTRA_TITLE, name);
                    try {
                        startActivityForResult(intent, SAVE);
                    } catch (RuntimeException e) {
                        say("No app on this tablet can save the file.");
                    }
                }
            });
        }
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        if (request != SAVE || result != RESULT_OK || data == null || pending == null) return;
        try (OutputStream out = getContentResolver().openOutputStream(data.getData())) {
            out.write(pending.getBytes("UTF-8"));
            say("Saved.");
        } catch (IOException e) {
            say("Could not save the file.");
        }
        pending = null;
    }

    private void say(String text) { Toast.makeText(this, text, Toast.LENGTH_LONG).show(); }
}
