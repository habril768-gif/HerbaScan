package com.example.herbascan

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Bitmap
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
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.toRequestBody
import retrofit2.Call
import retrofit2.Callback
import retrofit2.Response
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.io.ByteArrayOutputStream

class MainActivity : AppCompatActivity() {

    // ─── Vistas ───────────────────────────────────────────────────────────────
    private lateinit var imgPlanta: ImageView
    private lateinit var txtNombre: TextView
    private lateinit var txtPropiedades: TextView
    private lateinit var txtPreparacion: TextView
    private lateinit var txtConfianza: TextView
    private lateinit var btnCamara: Button
    private lateinit var btnGaleria: Button
    private lateinit var progressBar: ProgressBar

    // ─── Retrofit / API ───────────────────────────────────────────────────────
    private lateinit var apiService: ApiService

    /**
     * IMPORTANTE: Cambia esta IP por la IP local de tu PC donde corre el servidor Python.
     * En Windows: ejecuta `ipconfig` en cmd y busca "Dirección IPv4".
     * En Mac/Linux: ejecuta `ifconfig` o `ip addr`.
     * Ejemplo: "http://192.168.1.105:5000/"
     */
    private val BASE_URL = "http://192.168.1.XXX:5000/"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        // Inicializar vistas
        imgPlanta     = findViewById(R.id.imgPlanta)
        txtNombre     = findViewById(R.id.txtNombre)
        txtPropiedades = findViewById(R.id.txtPropiedades)
        txtPreparacion = findViewById(R.id.txtPreparacion)
        txtConfianza  = findViewById(R.id.txtConfianza)
        btnCamara     = findViewById(R.id.btnCamara)
        btnGaleria    = findViewById(R.id.btnGaleria)
        progressBar   = findViewById(R.id.progressBar)

        // Configurar Retrofit
        val retrofit = Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()

        apiService = retrofit.create(ApiService::class.java)

        // Botones
        btnCamara.setOnClickListener { checkCameraPermission() }
        btnGaleria.setOnClickListener { abrirGaleria() }
    }

    // ─── Cámara ───────────────────────────────────────────────────────────────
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
                val bitmap = result.data?.extras?.get("data") as? Bitmap ?: return@registerForActivityResult
                imgPlanta.setImageBitmap(bitmap)

                // Convertir Bitmap a bytes y enviar al servidor
                val stream = ByteArrayOutputStream()
                bitmap.compress(Bitmap.CompressFormat.JPEG, 90, stream)
                val imageBytes = stream.toByteArray()
                enviarImagen(imageBytes, "foto_camara.jpg")
            }
        }

    // ─── Galería ──────────────────────────────────────────────────────────────
    private fun abrirGaleria() {
        val intent = Intent(Intent.ACTION_PICK, MediaStore.Images.Media.EXTERNAL_CONTENT_URI)
        galleryLauncher.launch(intent)
    }

    private val galleryLauncher =
        registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
            if (result.resultCode == Activity.RESULT_OK) {
                val uri: Uri = result.data?.data ?: return@registerForActivityResult
                imgPlanta.setImageURI(uri)

                // Leer bytes desde la URI y enviar al servidor
                val imageBytes = contentResolver.openInputStream(uri)?.readBytes()
                    ?: run {
                        Toast.makeText(this, "No se pudo leer la imagen", Toast.LENGTH_SHORT).show()
                        return@registerForActivityResult
                    }
                enviarImagen(imageBytes, "imagen_galeria.jpg")
            }
        }

    // ─── Enviar imagen al servidor Python ─────────────────────────────────────
    private fun enviarImagen(imageBytes: ByteArray, nombreArchivo: String) {
        mostrarCargando(true)
        limpiarResultado()

        val requestBody = imageBytes.toRequestBody("image/jpeg".toMediaTypeOrNull())
        val part = MultipartBody.Part.createFormData("image", nombreArchivo, requestBody)

        apiService.subirImagen(part).enqueue(object : Callback<PlantaResponse> {

            override fun onResponse(call: Call<PlantaResponse>, response: Response<PlantaResponse>) {
                mostrarCargando(false)

                if (response.isSuccessful) {
                    val planta = response.body()
                    if (planta != null) {
                        mostrarResultado(planta)
                    } else {
                        Toast.makeText(
                            this@MainActivity,
                            "Respuesta vacía del servidor",
                            Toast.LENGTH_LONG
                        ).show()
                    }
                } else {
                    Toast.makeText(
                        this@MainActivity,
                        "Error del servidor: ${response.code()}",
                        Toast.LENGTH_LONG
                    ).show()
                }
            }

            override fun onFailure(call: Call<PlantaResponse>, t: Throwable) {
                mostrarCargando(false)
                Toast.makeText(
                    this@MainActivity,
                    "No se pudo conectar al servidor. ¿Está corriendo app.py?\nError: ${t.message}",
                    Toast.LENGTH_LONG
                ).show()
            }
        })
    }

    // ─── UI helpers ───────────────────────────────────────────────────────────
    private fun mostrarResultado(planta: PlantaResponse) {
        txtNombre.text      = planta.nombre
        txtPropiedades.text = planta.propiedades
        txtPreparacion.text = planta.preparacion
        txtConfianza.text   = "🎯 Confianza: ${planta.confianza}%"

        Toast.makeText(this, "✅ Planta identificada", Toast.LENGTH_SHORT).show()
    }

    private fun limpiarResultado() {
        txtNombre.text      = ""
        txtPropiedades.text = ""
        txtPreparacion.text = ""
        txtConfianza.text   = ""
    }

    private fun mostrarCargando(cargando: Boolean) {
        progressBar.visibility = if (cargando) View.VISIBLE else View.GONE
        btnCamara.isEnabled    = !cargando
        btnGaleria.isEnabled   = !cargando
    }
}
