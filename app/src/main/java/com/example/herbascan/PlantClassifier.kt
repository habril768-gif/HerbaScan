package com.example.herbascan

import android.content.Context
import android.graphics.Bitmap
import org.tensorflow.lite.Interpreter
import java.io.FileInputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.channels.FileChannel

class PlantClassifier(private val context: Context) {

    private val imageSize = 224
    private val labels: List<String>
    private val interpreter: Interpreter

    init {
        interpreter = Interpreter(loadModelFile("model.tflite"))
        labels = context.assets.open("labels.txt")
            .bufferedReader()
            .readLines()
    }

    private fun loadModelFile(modelName: String): ByteBuffer {
        val fileDescriptor = context.assets.openFd(modelName)
        val inputStream = FileInputStream(fileDescriptor.fileDescriptor)
        val fileChannel = inputStream.channel
        return fileChannel.map(
            FileChannel.MapMode.READ_ONLY,
            fileDescriptor.startOffset,
            fileDescriptor.declaredLength
        )
    }

    fun classify(bitmap: Bitmap): String {
        val resizedBitmap = Bitmap.createScaledBitmap(bitmap, imageSize, imageSize, true)

        val inputBuffer = ByteBuffer.allocateDirect(4 * imageSize * imageSize * 3)
        inputBuffer.order(ByteOrder.nativeOrder())

        for (y in 0 until imageSize) {
            for (x in 0 until imageSize) {
                val pixel = resizedBitmap.getPixel(x, y)

                val r = ((pixel shr 16) and 0xFF) / 255.0f
                val g = ((pixel shr 8) and 0xFF) / 255.0f
                val b = (pixel and 0xFF) / 255.0f

                inputBuffer.putFloat(r)
                inputBuffer.putFloat(g)
                inputBuffer.putFloat(b)
            }
        }

        val output = Array(1) { FloatArray( labels.size) }
        interpreter.run(inputBuffer, output)

        val maxIndex = output[0].indices.maxByOrNull { output[0][it] } ?: -1
        val confidence = output[0][maxIndex] * 100
        if (labels[maxIndex] == "No planta" && confidence > 75f) {
            return "No planta - ${"%.2f".format(confidence)}%"
        }

        if (confidence < 50f) {
            return "No identificada - ${"%.2f".format(confidence)}%"
        }

        return "${labels[maxIndex]} - ${"%.2f".format(confidence)}%"
    }
}