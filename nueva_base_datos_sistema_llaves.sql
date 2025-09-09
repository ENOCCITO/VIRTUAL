-- =====================================================
-- SISTEMA DE GESTIÓN DE LLAVES V2
-- Base de datos: sistema_llaves_v2
-- =====================================================

-- Crear la base de datos
CREATE DATABASE IF NOT EXISTS `sistema_llaves_v2` 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE `sistema_llaves_v2`;

-- =====================================================
-- TABLA: TIPOS DE PERSONAL
-- =====================================================
CREATE TABLE `tipos_personal` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `nombre` VARCHAR(50) NOT NULL UNIQUE,
    `descripcion` TEXT,
    `max_llaves_por_dia` INT DEFAULT 1,
    `permisos_especiales` BOOLEAN DEFAULT FALSE,
    `activo` BOOLEAN DEFAULT TRUE,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Insertar tipos de personal predefinidos
INSERT INTO `tipos_personal` (`nombre`, `descripcion`, `max_llaves_por_dia`, `permisos_especiales`) VALUES
('INSTRUCTOR', 'Personal instructor con acceso limitado a llaves', 1, FALSE),
('LIMPIEZA', 'Personal de aseo con permisos especiales', 0, TRUE),
('SEGURIDAD', 'Personal de seguridad con permisos especiales', 0, TRUE),
('ADMINISTRATIVO', 'Personal administrativo con acceso estándar', 2, FALSE),
('TÉCNICO', 'Personal técnico con acceso amplio', 3, FALSE);

-- =====================================================
-- TABLA: PERSONAL
-- =====================================================
CREATE TABLE `personal` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `tipo_personal_id` INT NOT NULL,
    `documento_tipo` VARCHAR(10) NOT NULL,
    `documento_numero` VARCHAR(20) NOT NULL UNIQUE,
    `nombres` VARCHAR(100) NOT NULL,
    `apellidos` VARCHAR(100) NOT NULL,
    `email` VARCHAR(254),
    `telefono` VARCHAR(15),
    `direccion` TEXT,
    `fecha_nacimiento` DATE,
    `genero` ENUM('M', 'F', 'O'),
    `huella_digital` LONGBLOB,
    `fecha_registro_huella` TIMESTAMP NULL,
    `activo` BOOLEAN DEFAULT TRUE,
    `fecha_contratacion` DATE,
    `fecha_terminacion` DATE NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `deleted_at` TIMESTAMP NULL,
    
    FOREIGN KEY (`tipo_personal_id`) REFERENCES `tipos_personal`(`id`) ON DELETE RESTRICT,
    INDEX `idx_documento` (`documento_tipo`, `documento_numero`),
    INDEX `idx_activo` (`activo`),
    INDEX `idx_tipo_personal` (`tipo_personal_id`)
);

-- =====================================================
-- TABLA: AMBIENTES
-- =====================================================
CREATE TABLE `ambientes` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `nombre` VARCHAR(255) NOT NULL,
    `descripcion` TEXT,
    `tipo_ambiente` VARCHAR(100),
    `capacidad` INT,
    `ubicacion` VARCHAR(255),
    `piso` VARCHAR(10),
    `edificio` VARCHAR(100),
    `estado` ENUM('DISPONIBLE', 'MANTENIMIENTO', 'OCUPADO', 'INACTIVO') DEFAULT 'DISPONIBLE',
    `activo` BOOLEAN DEFAULT TRUE,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `deleted_at` TIMESTAMP NULL,
    
    INDEX `idx_estado` (`estado`),
    INDEX `idx_activo` (`activo`),
    INDEX `idx_tipo_ambiente` (`tipo_ambiente`)
);

-- =====================================================
-- TABLA: LLAVES
-- =====================================================
CREATE TABLE `llaves` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `ambiente_id` INT NOT NULL,
    `codigo_llave` VARCHAR(50) NOT NULL UNIQUE,
    `tipo_llave` ENUM('MAESTRA', 'NORMAL', 'EMERGENCIA') DEFAULT 'NORMAL',
    `numero_tambor` INT,
    `numero_slot` INT,
    `descripcion` TEXT,
    `estado` ENUM('DISPONIBLE', 'ASIGNADA', 'PERDIDA', 'MANTENIMIENTO') DEFAULT 'DISPONIBLE',
    `activo` BOOLEAN DEFAULT TRUE,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `deleted_at` TIMESTAMP NULL,
    
    FOREIGN KEY (`ambiente_id`) REFERENCES `ambientes`(`id`) ON DELETE RESTRICT,
    INDEX `idx_codigo_llave` (`codigo_llave`),
    INDEX `idx_estado` (`estado`),
    INDEX `idx_ambiente` (`ambiente_id`)
);

-- =====================================================
-- TABLA: PROGRAMACIONES
-- =====================================================
CREATE TABLE `programaciones` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `ambiente_id` INT NOT NULL,
    `personal_id` INT NOT NULL,
    `personal_secundario_id` INT NULL,
    `tipo_programacion` ENUM('DIA_COMPLETO', 'MEDIO_DIA', 'HORARIO_ESPECIFICO') DEFAULT 'HORARIO_ESPECIFICO',
    `dia_semana` ENUM('LUNES', 'MARTES', 'MIERCOLES', 'JUEVES', 'VIERNES', 'SABADO', 'DOMINGO'),
    `hora_inicio` TIME,
    `hora_fin` TIME,
    `fecha_inicio` DATE NOT NULL,
    `fecha_fin` DATE NULL,
    `activo` BOOLEAN DEFAULT TRUE,
    `notas` TEXT,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `deleted_at` TIMESTAMP NULL,
    
    FOREIGN KEY (`ambiente_id`) REFERENCES `ambientes`(`id`) ON DELETE RESTRICT,
    FOREIGN KEY (`personal_id`) REFERENCES `personal`(`id`) ON DELETE RESTRICT,
    FOREIGN KEY (`personal_secundario_id`) REFERENCES `personal`(`id`) ON DELETE SET NULL,
    INDEX `idx_ambiente` (`ambiente_id`),
    INDEX `idx_personal` (`personal_id`),
    INDEX `idx_fecha_inicio` (`fecha_inicio`),
    INDEX `idx_activo` (`activo`)
);

-- =====================================================
-- TABLA: ASIGNACIONES DE LLAVES
-- =====================================================
CREATE TABLE `asignaciones_llaves` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `llave_id` INT NOT NULL,
    `personal_id` INT NOT NULL,
    `programacion_id` INT NULL,
    `fecha_asignacion` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `fecha_devolucion` TIMESTAMP NULL,
    `fecha_limite` TIMESTAMP NULL,
    `estado` ENUM('ACTIVA', 'DEVUELTA', 'VENCIDA', 'PERDIDA') DEFAULT 'ACTIVA',
    `motivo` TEXT,
    `notas` TEXT,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (`llave_id`) REFERENCES `llaves`(`id`) ON DELETE RESTRICT,
    FOREIGN KEY (`personal_id`) REFERENCES `personal`(`id`) ON DELETE RESTRICT,
    FOREIGN KEY (`programacion_id`) REFERENCES `programaciones`(`id`) ON DELETE SET NULL,
    INDEX `idx_llave` (`llave_id`),
    INDEX `idx_personal` (`personal_id`),
    INDEX `idx_estado` (`estado`),
    INDEX `idx_fecha_asignacion` (`fecha_asignacion`)
);

-- =====================================================
-- TABLA: LOGS DE ACCESO
-- =====================================================
CREATE TABLE `logs_acceso` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `personal_id` INT NOT NULL,
    `ambiente_id` INT NULL,
    `llave_id` INT NULL,
    `tipo_accion` ENUM('ENTRADA', 'SALIDA', 'ASIGNACION', 'DEVOLUCION', 'VERIFICACION') NOT NULL,
    `fecha_hora` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `exitoso` BOOLEAN DEFAULT TRUE,
    `calidad_huella` INT NULL,
    `ip_address` VARCHAR(45),
    `user_agent` TEXT,
    `notas` TEXT,
    
    FOREIGN KEY (`personal_id`) REFERENCES `personal`(`id`) ON DELETE RESTRICT,
    FOREIGN KEY (`ambiente_id`) REFERENCES `ambientes`(`id`) ON DELETE SET NULL,
    FOREIGN KEY (`llave_id`) REFERENCES `llaves`(`id`) ON DELETE SET NULL,
    INDEX `idx_personal` (`personal_id`),
    INDEX `idx_fecha_hora` (`fecha_hora`),
    INDEX `idx_tipo_accion` (`tipo_accion`),
    INDEX `idx_exitoso` (`exitoso`)
);

-- =====================================================
-- TABLA: ADMINISTRADORES
-- =====================================================
CREATE TABLE `administradores` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(150) NOT NULL UNIQUE,
    `email` VARCHAR(254) NOT NULL UNIQUE,
    `password` VARCHAR(128) NOT NULL,
    `nombres` VARCHAR(100) NOT NULL,
    `apellidos` VARCHAR(100) NOT NULL,
    `huella_digital` LONGBLOB NULL,
    `ultima_actualizacion_huella` TIMESTAMP NULL,
    `intentos_fallidos` INT DEFAULT 0,
    `cuenta_bloqueada_hasta` TIMESTAMP NULL,
    `is_staff` BOOLEAN DEFAULT FALSE,
    `is_superuser` BOOLEAN DEFAULT FALSE,
    `is_active` BOOLEAN DEFAULT TRUE,
    `last_login` TIMESTAMP NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX `idx_username` (`username`),
    INDEX `idx_email` (`email`),
    INDEX `idx_is_active` (`is_active`)
);

-- =====================================================
-- TABLA: CONFIGURACIONES DEL SISTEMA
-- =====================================================
CREATE TABLE `configuraciones_sistema` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `clave` VARCHAR(100) NOT NULL UNIQUE,
    `valor` TEXT NOT NULL,
    `descripcion` TEXT,
    `tipo` ENUM('STRING', 'INTEGER', 'BOOLEAN', 'JSON') DEFAULT 'STRING',
    `activo` BOOLEAN DEFAULT TRUE,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Insertar configuraciones por defecto
INSERT INTO `configuraciones_sistema` (`clave`, `valor`, `descripcion`, `tipo`) VALUES
('max_intentos_login', '3', 'Máximo número de intentos de login fallidos', 'INTEGER'),
('tiempo_bloqueo_cuenta', '30', 'Tiempo de bloqueo de cuenta en minutos', 'INTEGER'),
('tiempo_vencimiento_llave', '24', 'Tiempo de vencimiento de llave en horas', 'INTEGER'),
('notificaciones_email', 'true', 'Habilitar notificaciones por email', 'BOOLEAN'),
('smtp_server', 'localhost', 'Servidor SMTP para emails', 'STRING'),
('smtp_port', '587', 'Puerto SMTP', 'INTEGER'),
('smtp_username', '', 'Usuario SMTP', 'STRING'),
('smtp_password', '', 'Contraseña SMTP', 'STRING');

-- =====================================================
-- TABLA: REPORTES
-- =====================================================
CREATE TABLE `reportes` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `nombre` VARCHAR(200) NOT NULL,
    `tipo_reporte` ENUM('ASIGNACIONES', 'ACCESOS', 'PERSONAL', 'AMBIENTES', 'LLAVES') NOT NULL,
    `formato` ENUM('PDF', 'EXCEL', 'CSV') DEFAULT 'PDF',
    `fecha_desde` DATE NULL,
    `fecha_hasta` DATE NULL,
    `filtros` JSON NULL,
    `ruta_archivo` VARCHAR(500) NULL,
    `tamaño_archivo` INT NULL,
    `generado_por` INT NOT NULL,
    `generado_en` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `descargas` INT DEFAULT 0,
    
    FOREIGN KEY (`generado_por`) REFERENCES `administradores`(`id`) ON DELETE RESTRICT,
    INDEX `idx_tipo_reporte` (`tipo_reporte`),
    INDEX `idx_generado_en` (`generado_en`),
    INDEX `idx_generado_por` (`generado_por`)
);

-- =====================================================
-- VISTAS ÚTILES
-- =====================================================

-- Vista para personal con información completa
CREATE VIEW `v_personal_completo` AS
SELECT 
    p.id,
    p.documento_tipo,
    p.documento_numero,
    p.nombres,
    p.apellidos,
    p.email,
    p.telefono,
    p.activo,
    tp.nombre as tipo_personal,
    tp.max_llaves_por_dia,
    tp.permisos_especiales,
    CASE 
        WHEN p.huella_digital IS NOT NULL THEN 'REGISTRADA'
        ELSE 'NO_REGISTRADA'
    END as estado_huella,
    p.fecha_registro_huella,
    p.created_at
FROM `personal` p
JOIN `tipos_personal` tp ON p.tipo_personal_id = tp.id
WHERE p.deleted_at IS NULL;

-- Vista para ambientes con llaves
CREATE VIEW `v_ambientes_con_llaves` AS
SELECT 
    a.id,
    a.nombre,
    a.descripcion,
    a.tipo_ambiente,
    a.estado as estado_ambiente,
    COUNT(l.id) as total_llaves,
    SUM(CASE WHEN l.estado = 'DISPONIBLE' THEN 1 ELSE 0 END) as llaves_disponibles,
    SUM(CASE WHEN l.estado = 'ASIGNADA' THEN 1 ELSE 0 END) as llaves_asignadas
FROM `ambientes` a
LEFT JOIN `llaves` l ON a.id = l.ambiente_id AND l.deleted_at IS NULL
WHERE a.deleted_at IS NULL
GROUP BY a.id;

-- Vista para asignaciones activas
CREATE VIEW `v_asignaciones_activas` AS
SELECT 
    al.id,
    al.fecha_asignacion,
    al.fecha_limite,
    al.estado,
    p.nombres as personal_nombres,
    p.apellidos as personal_apellidos,
    p.documento_numero,
    tp.nombre as tipo_personal,
    a.nombre as ambiente_nombre,
    l.codigo_llave,
    pr.tipo_programacion
FROM `asignaciones_llaves` al
JOIN `personal` p ON al.personal_id = p.id
JOIN `tipos_personal` tp ON p.tipo_personal_id = tp.id
JOIN `llaves` l ON al.llave_id = l.id
JOIN `ambientes` a ON l.ambiente_id = a.id
LEFT JOIN `programaciones` pr ON al.programacion_id = pr.id
WHERE al.estado = 'ACTIVA' AND p.deleted_at IS NULL;

-- =====================================================
-- PROCEDIMIENTOS ALMACENADOS ÚTILES
-- =====================================================

-- Procedimiento para asignar llave
DELIMITER //
CREATE PROCEDURE `sp_asignar_llave`(
    IN p_llave_id INT,
    IN p_personal_id INT,
    IN p_programacion_id INT NULL,
    IN p_motivo TEXT,
    IN p_horas_limite INT DEFAULT 24
)
BEGIN
    DECLARE v_llave_disponible BOOLEAN DEFAULT FALSE;
    DECLARE v_personal_activo BOOLEAN DEFAULT FALSE;
    DECLARE v_max_llaves INT DEFAULT 1;
    DECLARE v_llaves_activas INT DEFAULT 0;
    
    -- Verificar que la llave esté disponible
    SELECT COUNT(*) > 0 INTO v_llave_disponible
    FROM `llaves` 
    WHERE id = p_llave_id AND estado = 'DISPONIBLE' AND activo = TRUE;
    
    -- Verificar que el personal esté activo
    SELECT COUNT(*) > 0 INTO v_personal_activo
    FROM `personal` 
    WHERE id = p_personal_id AND activo = TRUE AND deleted_at IS NULL;
    
    -- Obtener máximo de llaves permitidas para el tipo de personal
    SELECT tp.max_llaves_por_dia INTO v_max_llaves
    FROM `personal` p
    JOIN `tipos_personal` tp ON p.tipo_personal_id = tp.id
    WHERE p.id = p_personal_id;
    
    -- Contar llaves activas del personal
    SELECT COUNT(*) INTO v_llaves_activas
    FROM `asignaciones_llaves` al
    WHERE al.personal_id = p_personal_id AND al.estado = 'ACTIVA';
    
    -- Validaciones
    IF NOT v_llave_disponible THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'La llave no está disponible';
    END IF;
    
    IF NOT v_personal_activo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El personal no está activo';
    END IF;
    
    IF v_llaves_activas >= v_max_llaves THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El personal ha alcanzado el límite de llaves asignadas';
    END IF;
    
    -- Realizar la asignación
    INSERT INTO `asignaciones_llaves` (
        llave_id, personal_id, programacion_id, 
        fecha_limite, motivo, estado
    ) VALUES (
        p_llave_id, p_personal_id, p_programacion_id,
        DATE_ADD(NOW(), INTERVAL p_horas_limite HOUR), p_motivo, 'ACTIVA'
    );
    
    -- Actualizar estado de la llave
    UPDATE `llaves` SET estado = 'ASIGNADA' WHERE id = p_llave_id;
    
    -- Registrar log
    INSERT INTO `logs_acceso` (
        personal_id, llave_id, tipo_accion, exitoso, notas
    ) VALUES (
        p_personal_id, p_llave_id, 'ASIGNACION', TRUE, p_motivo
    );
    
END //
DELIMITER ;

-- Procedimiento para devolver llave
DELIMITER //
CREATE PROCEDURE `sp_devolver_llave`(
    IN p_asignacion_id INT,
    IN p_notas TEXT
)
BEGIN
    DECLARE v_llave_id INT;
    DECLARE v_personal_id INT;
    
    -- Obtener información de la asignación
    SELECT llave_id, personal_id INTO v_llave_id, v_personal_id
    FROM `asignaciones_llaves`
    WHERE id = p_asignacion_id AND estado = 'ACTIVA';
    
    IF v_llave_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Asignación no encontrada o ya devuelta';
    END IF;
    
    -- Actualizar asignación
    UPDATE `asignaciones_llaves` 
    SET estado = 'DEVUELTA', fecha_devolucion = NOW(), notas = p_notas
    WHERE id = p_asignacion_id;
    
    -- Liberar llave
    UPDATE `llaves` SET estado = 'DISPONIBLE' WHERE id = v_llave_id;
    
    -- Registrar log
    INSERT INTO `logs_acceso` (
        personal_id, llave_id, tipo_accion, exitoso, notas
    ) VALUES (
        v_personal_id, v_llave_id, 'DEVOLUCION', TRUE, p_notas
    );
    
END //
DELIMITER ;

-- =====================================================
-- TRIGGERS PARA MANTENER INTEGRIDAD
-- =====================================================

-- Trigger para actualizar updated_at automáticamente
DELIMITER //
CREATE TRIGGER `tr_personal_update` 
BEFORE UPDATE ON `personal`
FOR EACH ROW
SET NEW.updated_at = CURRENT_TIMESTAMP;
//
DELIMITER ;

DELIMITER //
CREATE TRIGGER `tr_ambientes_update` 
BEFORE UPDATE ON `ambientes`
FOR EACH ROW
SET NEW.updated_at = CURRENT_TIMESTAMP;
//
DELIMITER ;

DELIMITER //
CREATE TRIGGER `tr_llaves_update` 
BEFORE UPDATE ON `llaves`
FOR EACH ROW
SET NEW.updated_at = CURRENT_TIMESTAMP;
//
DELIMITER ;

-- Trigger para verificar que no se asignen llaves a personal inactivo
DELIMITER //
CREATE TRIGGER `tr_asignacion_personal_activo`
BEFORE INSERT ON `asignaciones_llaves`
FOR EACH ROW
BEGIN
    DECLARE v_personal_activo BOOLEAN DEFAULT FALSE;
    
    SELECT activo INTO v_personal_activo
    FROM `personal`
    WHERE id = NEW.personal_id;
    
    IF NOT v_personal_activo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'No se puede asignar llave a personal inactivo';
    END IF;
END //
DELIMITER ;

-- =====================================================
-- ÍNDICES ADICIONALES PARA OPTIMIZACIÓN
-- =====================================================

-- Índices para búsquedas frecuentes
CREATE INDEX `idx_personal_nombres` ON `personal` (`nombres`, `apellidos`);
CREATE INDEX `idx_personal_documento` ON `personal` (`documento_tipo`, `documento_numero`);
CREATE INDEX `idx_ambiente_nombre` ON `ambientes` (`nombre`);
CREATE INDEX `idx_llave_codigo` ON `llaves` (`codigo_llave`);
CREATE INDEX `idx_asignacion_fechas` ON `asignaciones_llaves` (`fecha_asignacion`, `fecha_devolucion`);
CREATE INDEX `idx_log_fecha` ON `logs_acceso` (`fecha_hora`);

-- =====================================================
-- DATOS DE PRUEBA (OPCIONAL)
-- =====================================================

-- Insertar algunos ambientes de ejemplo
INSERT INTO `ambientes` (`nombre`, `descripcion`, `tipo_ambiente`, `capacidad`, `ubicacion`, `piso`, `edificio`) VALUES
('Aula 101', 'Aula de informática principal', 'AULA', 30, 'Edificio A', '1', 'Edificio Principal'),
('Laboratorio 201', 'Laboratorio de electrónica', 'LABORATORIO', 20, 'Edificio B', '2', 'Edificio Técnico'),
('Oficina Administrativa', 'Oficina de administración', 'OFICINA', 5, 'Edificio A', '1', 'Edificio Principal'),
('Taller Mecánica', 'Taller de mecánica automotriz', 'TALLER', 15, 'Edificio C', '1', 'Edificio Talleres'),
('Auditorio', 'Auditorio principal', 'AUDITORIO', 100, 'Edificio A', '2', 'Edificio Principal');

-- Insertar llaves para los ambientes
INSERT INTO `llaves` (`ambiente_id`, `codigo_llave`, `tipo_llave`, `numero_tambor`, `numero_slot`, `descripcion`) VALUES
(1, 'A101-001', 'NORMAL', 1, 1, 'Llave principal Aula 101'),
(1, 'A101-002', 'EMERGENCIA', 1, 2, 'Llave de emergencia Aula 101'),
(2, 'L201-001', 'NORMAL', 1, 3, 'Llave principal Laboratorio 201'),
(3, 'OA-001', 'MAESTRA', 1, 4, 'Llave maestra oficina administrativa'),
(4, 'TM-001', 'NORMAL', 1, 5, 'Llave principal Taller Mecánica'),
(5, 'AUD-001', 'NORMAL', 1, 6, 'Llave principal Auditorio');

-- Insertar administrador por defecto
INSERT INTO `administradores` (`username`, `email`, `password`, `nombres`, `apellidos`, `is_staff`, `is_superuser`) VALUES
('admin', 'admin@sistema.com', 'pbkdf2_sha256$600000$hash_aqui', 'Administrador', 'Sistema', TRUE, TRUE);

-- =====================================================
-- FIN DEL SCRIPT
-- =====================================================

-- Mensaje de confirmación
SELECT 'Base de datos sistema_llaves_v2 creada exitosamente!' as mensaje;
