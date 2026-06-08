package com.example.herbascan

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Bundle
import android.provider.MediaStore
import android.view.View
import android.widget.Button
import android.widget.ImageView
import android.widget.ProgressBar
import android.widget.TextView
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.opencv.android.OpenCVLoader
import org.json.JSONObject
import androidx.core.content.FileProvider
import java.io.File

/**
 * MainActivity — HerbaScan
 * ────────────────────────
 * Versión offline: toda la inferencia ocurre en el dispositivo.
 * No requiere servidor Python ni conexión de red.
 *
 * Flujo:
 *   1. Usuario toma foto o selecciona imagen de galería
 *   2. PlantClassifier extrae características HOG + HSV en el dispositivo
 *   3. ONNX Runtime ejecuta el SVM internamente
 *   4. Se muestra el resultado: nombre, propiedades, preparación y confianza
 */
class MainActivity : AppCompatActivity() {

    private lateinit var imgPlanta:     ImageView
    private lateinit var txtNombre:     TextView
    private lateinit var txtPropiedades: TextView
    private lateinit var txtPreparacion: TextView
    private lateinit var btnCamara:     Button
    private lateinit var btnGaleria:    Button
    private lateinit var progressBar:   ProgressBar

    private var imageUri: Uri? = null

    // Motor de inferencia local (reemplaza el servidor Flask)
    private lateinit var classifier: PlantClassifier

    // ── Ciclo de vida ─────────────────────────────────────────────────────────

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        bindViews()
        initOpenCV()
        initClassifier()

        btnCamara.setOnClickListener  { checkCameraPermission() }
        btnGaleria.setOnClickListener { abrirGaleria() }
    }

    // ── Inicialización ────────────────────────────────────────────────────────

    private fun bindViews() {
        imgPlanta      = findViewById(R.id.imgPlanta)
        txtNombre      = findViewById(R.id.txtNombre)
        txtPropiedades = findViewById(R.id.txtPropiedades)
        txtPreparacion = findViewById(R.id.txtPreparacion)
        btnCamara      = findViewById(R.id.btnCamara)
        btnGaleria     = findViewById(R.id.btnGaleria)
        progressBar    = findViewById(R.id.progressBar)
    }

    private fun initOpenCV() {
        if (!OpenCVLoader.initLocal()) {
            Toast.makeText(this, "Error al inicializar OpenCV", Toast.LENGTH_LONG).show()
        }
    }

    private fun initClassifier() {
        // Crear el clasificador en un hilo de fondo para no bloquear la UI
        lifecycleScope.launch(Dispatchers.IO) {
            try {
                classifier = PlantClassifier(applicationContext)
            } catch (e: Exception) {
                withContext(Dispatchers.Main) {
                    Toast.makeText(
                        this@MainActivity,
                        "No se pudo cargar el modelo.\n" +
                                "Asegúrate de copiar 'model.tflite' y 'labels.txt' a assets/",
                        Toast.LENGTH_LONG
                    ).show()
                }
            }
        }
    }

    // ── Cámara ────────────────────────────────────────────────────────────────

    private fun checkCameraPermission() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA)
            != PackageManager.PERMISSION_GRANTED
        ) {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.CAMERA), 100)
        } else {
            abrirCamara()
        }
    }

    private fun abrirCamara() {
        val intent = Intent(MediaStore.ACTION_IMAGE_CAPTURE)
        cameraLauncher.launch(intent)
    }

    private val cameraLauncher =
        registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
            if (result.resultCode == Activity.RESULT_OK) {
                val bitmap = result.data?.extras?.get("data") as? Bitmap
                    ?: return@registerForActivityResult
                imgPlanta.setImageBitmap(bitmap)
                clasificarImagen(bitmap)
            }
        }

    // ── Galería ───────────────────────────────────────────────────────────────

    private fun abrirGaleria() {
        val intent = Intent(Intent.ACTION_PICK, MediaStore.Images.Media.EXTERNAL_CONTENT_URI)
        galleryLauncher.launch(intent)
    }

    private val galleryLauncher =
        registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
            if (result.resultCode == Activity.RESULT_OK) {
                imageUri = result.data?.data ?: return@registerForActivityResult
                imgPlanta.setImageURI(imageUri)

                val bitmap = uriToBitmap(imageUri!!)
                if (bitmap != null) {
                    clasificarImagen(bitmap)
                } else {
                    Toast.makeText(this, "No se pudo leer la imagen", Toast.LENGTH_SHORT).show()
                }
            }
        }

    private fun uriToBitmap(uri: Uri): Bitmap? =
        try {
            contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it) }
        } catch (e: Exception) {
            null
        }

    // ── Clasificación local ───────────────────────────────────────────────────

    /**
     * Ejecuta la clasificación en un hilo de fondo (IO) y
     * actualiza la UI en el hilo principal cuando termina.
     */
    private fun clasificarImagen(bitmap: Bitmap) {
        if (!::classifier.isInitialized) {
            Toast.makeText(this, "El modelo aún se está cargando…", Toast.LENGTH_SHORT).show()
            return
        }

        // Mostrar indicador de carga
        progressBar.visibility = View.VISIBLE
        btnCamara.isEnabled    = false
        btnGaleria.isEnabled   = false
        txtNombre.text         = "Analizando planta..."
        txtPropiedades.text    = ""
        txtPreparacion.text    = ""

        lifecycleScope.launch(Dispatchers.IO) {
            val result = try {
                classifier.classify(bitmap)
            } catch (e: Exception) {
                null
            }

            withContext(Dispatchers.Main) {
                progressBar.visibility = View.GONE
                btnCamara.isEnabled    = true
                btnGaleria.isEnabled   = true

                if (result != null) {
                    mostrarResultado(result)
                } else {
                    txtNombre.text      = "Error al analizar la imagen"
                    txtPropiedades.text = ""
                    txtPreparacion.text = ""
                    Toast.makeText(this@MainActivity, "Error en la clasificación", Toast.LENGTH_SHORT).show()
                }
            }
        }
    }
    private fun mostrarResultado(result: String) {
        val nombreDetectado = result.substringBefore(" - ").trim()

        try {
            val json = assets.open("plantas_info.json")
                .bufferedReader()
                .use { it.readText() }

            val info = JSONObject(json).getJSONObject("info")

            if (info.has(nombreDetectado)) {
                val planta = info.getJSONObject(nombreDetectado)

                txtNombre.text = planta.getString("nombre")
                txtPropiedades.text = planta.getString("propiedades")
                txtPreparacion.text = planta.getString("preparacion")
            } else {
                txtNombre.text = result
                txtPropiedades.text = "No se encontró información para: $nombreDetectado"
                txtPreparacion.text = ""
            }

            Toast.makeText(
                this,
                "$result",
                Toast.LENGTH_SHORT
            ).show()

        } catch (e: Exception) {
            txtNombre.text = result
            txtPropiedades.text = "Error al leer plantas_info.json"
            txtPreparacion.text = e.message
        }
    }
}
