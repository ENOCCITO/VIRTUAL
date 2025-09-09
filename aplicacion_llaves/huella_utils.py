# -*- coding: utf-8 -*-
"""
Utilidades para el manejo de huellas digitales
Comunicación con sensor de huella en puerto COM3
"""

import serial
import time
import base64
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class SensorHuella:
    """
    Clase para manejar la comunicación con el sensor de huella
    """
    
    def __init__(self, puerto='COM3', baudrate=9600, timeout=5):
        self.puerto = puerto
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial_connection = None
        self.conectado = False
    
    def conectar(self) -> bool:
        """
        Conectar al sensor de huella
        """
        try:
            self.serial_connection = serial.Serial(
                port=self.puerto,
                baudrate=self.baudrate,
                timeout=self.timeout
            )
            self.conectado = True
            logger.info(f"Conectado al sensor de huella en {self.puerto}")
            return True
        except Exception as e:
            logger.error(f"Error al conectar al sensor: {str(e)}")
            self.conectado = False
            return False
    
    def desconectar(self):
        """
        Desconectar del sensor
        """
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
        self.conectado = False
        logger.info("Desconectado del sensor de huella")
    
    def enviar_comando(self, comando: bytes) -> Optional[bytes]:
        """
        Enviar comando al sensor
        """
        if not self.conectado:
            return None
        
        try:
            self.serial_connection.write(comando)
            time.sleep(0.1)  # Pequeña pausa para respuesta
            respuesta = self.serial_connection.read_all()
            return respuesta
        except Exception as e:
            logger.error(f"Error al enviar comando: {str(e)}")
            return None
    
    def inicializar_sensor(self) -> bool:
        """
        Inicializar el sensor de huella
        """
        try:
            # Comando de inicialización (ajustar según el protocolo del sensor)
            comando_inicio = b'\x01\x00\x00\x00\x01'  # Ejemplo
            respuesta = self.enviar_comando(comando_inicio)
            
            if respuesta and len(respuesta) > 0:
                logger.info("Sensor inicializado correctamente")
                return True
            else:
                logger.warning("No se recibió respuesta del sensor")
                return False
        except Exception as e:
            logger.error(f"Error al inicializar sensor: {str(e)}")
            return False
    
    def capturar_huella(self) -> Optional[Dict[str, Any]]:
        """
        Capturar huella del sensor
        """
        if not self.conectado:
            logger.error("Sensor no conectado")
            return None
        
        try:
            # Comando para capturar huella (ajustar según protocolo)
            comando_captura = b'\x02\x00\x00\x00\x02'  # Ejemplo
            respuesta = self.enviar_comando(comando_captura)
            
            if respuesta and len(respuesta) > 0:
                # Procesar respuesta y extraer datos de huella
                datos_huella = self.procesar_respuesta_huella(respuesta)
                
                if datos_huella:
                    return {
                        'datos': datos_huella,
                        'timestamp': time.time(),
                        'calidad': self.calcular_calidad(datos_huella),
                        'puerto': self.puerto,
                        'tamaño': len(datos_huella)
                    }
            
            logger.warning("No se pudo capturar la huella")
            return None
            
        except Exception as e:
            logger.error(f"Error al capturar huella: {str(e)}")
            return None
    
    def procesar_respuesta_huella(self, respuesta: bytes) -> Optional[bytes]:
        """
        Procesar respuesta del sensor y extraer datos de huella
        """
        try:
            # Aquí se procesaría la respuesta según el protocolo específico del sensor
            # Por ahora simulamos el procesamiento
            
            if len(respuesta) >= 10:  # Mínimo tamaño esperado
                # Extraer datos de huella (ajustar según protocolo)
                datos_huella = respuesta[5:-2]  # Ejemplo: saltar header y checksum
                return datos_huella
            
            return None
        except Exception as e:
            logger.error(f"Error al procesar respuesta: {str(e)}")
            return None
    
    def calcular_calidad(self, datos_huella: bytes) -> int:
        """
        Calcular calidad de la huella capturada
        """
        try:
            # Algoritmo simple para calcular calidad
            # En producción usar algoritmos más sofisticados
            
            if not datos_huella:
                return 0
            
            # Calcular entropía de los datos
            frecuencias = {}
            for byte in datos_huella:
                frecuencias[byte] = frecuencias.get(byte, 0) + 1
            
            # Calcular entropía
            total_bytes = len(datos_huella)
            entropia = 0
            for freq in frecuencias.values():
                prob = freq / total_bytes
                entropia -= prob * (prob.bit_length() - 1)
            
            # Normalizar a escala 0-100
            calidad = min(100, max(0, int(entropia * 10)))
            return calidad
            
        except Exception as e:
            logger.error(f"Error al calcular calidad: {str(e)}")
            return 50  # Calidad media por defecto
    
    def verificar_huella(self, huella_almacenada: bytes) -> bool:
        """
        Verificar huella capturada contra huella almacenada
        """
        try:
            # Capturar nueva huella
            nueva_huella = self.capturar_huella()
            
            if not nueva_huella or not huella_almacenada:
                return False
            
            # Comparar huellas (ajustar algoritmo según necesidades)
            return self.comparar_huellas(nueva_huella['datos'], huella_almacenada)
            
        except Exception as e:
            logger.error(f"Error al verificar huella: {str(e)}")
            return False
    
    def comparar_huellas(self, huella1: bytes, huella2: bytes) -> bool:
        """
        Comparar dos huellas digitales
        """
        try:
            # Algoritmo simple de comparación
            # En producción usar algoritmos más sofisticados
            
            if len(huella1) != len(huella2):
                return False
            
            # Calcular similitud
            diferencias = 0
            for i in range(len(huella1)):
                if huella1[i] != huella2[i]:
                    diferencias += 1
            
            similitud = 1 - (diferencias / len(huella1))
            umbral_similitud = 0.8  # 80% de similitud
            
            return similitud >= umbral_similitud
            
        except Exception as e:
            logger.error(f"Error al comparar huellas: {str(e)}")
            return False


def capturar_huella_simulada() -> Dict[str, Any]:
    """
    Función para simular captura de huella (para desarrollo)
    """
    import random
    
    # Simular datos de huella
    datos_huella = bytes([random.randint(0, 255) for _ in range(512)])
    
    return {
        'datos': datos_huella,
        'timestamp': time.time(),
        'calidad': random.randint(70, 95),
        'puerto': 'COM3',
        'tamaño': len(datos_huella),
        'simulado': True
    }


def procesar_huella_para_almacenamiento(datos_huella: bytes) -> str:
    """
    Convertir datos de huella a formato para almacenamiento
    """
    try:
        # Codificar en base64 para almacenamiento
        return base64.b64encode(datos_huella).decode('utf-8')
    except Exception as e:
        logger.error(f"Error al procesar huella: {str(e)}")
        return ""


def decodificar_huella_desde_almacenamiento(huella_codificada: str) -> Optional[bytes]:
    """
    Decodificar huella desde formato de almacenamiento
    """
    try:
        return base64.b64decode(huella_codificada.encode('utf-8'))
    except Exception as e:
        logger.error(f"Error al decodificar huella: {str(e)}")
        return None
