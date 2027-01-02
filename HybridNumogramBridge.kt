package com.amelia.bridge

import android.content.Context
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform

/** Kotlin boundary for AmeliaHybridNumogram.py. Not yet packaged by any workflow. */
class HybridNumogramBridge(private val context: Context) {
    private fun module() = run {
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(context.applicationContext))
        }
        Python.getInstance().getModule("AmeliaHybridNumogram")
    }

    fun initialize(): String =
        module().callAttr("initialize_system", context.filesDir.absolutePath).toString()

    fun status(): String = module().callAttr("get_status").toString()

    fun transition(contextJson: String = "{}"): String =
        module().callAttr("transition", contextJson).toString()
}
