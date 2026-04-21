use ClinicaVeterinaria;
go

-- cifrado
create master key encryption by password = 'ClinicaVeterinaria#999';
go

create certificate cer_clinica
    with subject = 'Certificado Clinica Veterinaria';
go

create symmetric key key_clinica
    with algorithm = AES_256
    encryption by certificate cer_clinica;
go

-- tabla duenos
create table duenos (
    dueno_id           int identity(1,1) primary key,
    nombre_completo    varchar(100) not null,
    email              varchar(100) not null,
    telefono           varchar(20),
    direccion          varchar(150),
    tipo_documento     varchar(20),
    numero_documento   varbinary(max),
    fecha_registro     date default getdate(),
    fecha_modificacion datetime default getdate()
);
go

-- tabla mascotas
create table mascotas (
    mascota_id         int identity(1,1) primary key,
    nombre             varchar(50) not null,
    especie            varchar(50),
    raza               varchar(50),
    edad               int,
    peso               decimal(5,2),
    dueno_id           int not null,
    fecha_modificacion datetime default getdate(),
    constraint fk_mascotas_duenos foreign key (dueno_id)
        references duenos(dueno_id)
);
go

-- tabla veterinarios
create table veterinarios (
    veterinario_id     int identity(1,1) primary key,
    nombre_completo    varchar(100) not null,
    especialidad       varchar(50),
    cedula_profesional varbinary(max),
    usuario            varchar(50) not null unique,
    contrasena         varbinary(max),
    estado             varchar(20) default 'Activo',
    fecha_modificacion datetime default getdate()
);
go

-- tabla consultas
create table consultas (
    consulta_id        int identity(1,1) primary key,
    mascota_id         int not null,
    veterinario_id     int not null,
    fecha_consulta     datetime default getdate(),
    motivo             varchar(250),
    estado             varchar(20) default 'Pendiente',
    fecha_modificacion datetime default getdate(),
    constraint fk_consultas_mascotas foreign key (mascota_id)
        references mascotas(mascota_id),
    constraint fk_consultas_veterinarios foreign key (veterinario_id)
        references veterinarios(veterinario_id)
);
go

-- tabla tratamientos
create table tratamientos (
    tratamiento_id     int identity(1,1) primary key,
    consulta_id        int not null,
    diagnostico        varbinary(max),
    tratamiento        varbinary(max),
    observaciones      varbinary(max),
    fecha_modificacion datetime default getdate(),
    constraint fk_tratamientos_consultas foreign key (consulta_id)
        references consultas(consulta_id)
);
go

-- tabla facturas
create table facturas (
    factura_id         int identity(1,1) primary key,
    consulta_id        int not null,
    fecha              date default getdate(),
    total              decimal(10,2),
    metodo_pago        varchar(30),
    referencia_pago    varbinary(max),
    fecha_modificacion datetime default getdate(),
    constraint fk_facturas_consultas foreign key (consulta_id)
        references consultas(consulta_id)
);
go

-- tabla detalle_facturas
create table detalle_facturas (
    detalle_id         int identity(1,1) primary key,
    factura_id         int not null,
    concepto           varchar(100),
    cantidad           int,
    precio_unitario    decimal(10,2),
    subtotal           decimal(10,2),
    fecha_modificacion datetime default getdate(),
    constraint fk_detalle_facturas foreign key (factura_id)
        references facturas(factura_id)
);
go

-- indices
create unique index ix_duenos_email   on duenos(email);
create index ix_consultas_fecha       on consultas(fecha_consulta);
create index ix_consultas_estado      on consultas(estado);
create index ix_facturas_fecha        on facturas(fecha);
create index ix_mascotas_dueno        on mascotas(dueno_id);
go

-- auditoria duenos
create table auditoria_duenos (
    auditoria_id    int identity(1,1) primary key,
    dueno_id        int,
    accion          varchar(10),
    nombre_completo varchar(100),
    email           varchar(100),
    telefono        varchar(20),
    usuario_bd      varchar(100),
    fecha_accion    datetime default getdate()
);
go

-- auditoria mascotas
create table auditoria_mascotas (
    auditoria_id int identity(1,1) primary key,
    mascota_id   int,
    accion       varchar(10),
    nombre       varchar(50),
    especie      varchar(50),
    dueno_id     int,
    usuario_bd   varchar(100),
    fecha_accion datetime default getdate()
);
go

-- auditoria veterinarios
create table auditoria_veterinarios (
    auditoria_id    int identity(1,1) primary key,
    veterinario_id  int,
    accion          varchar(10),
    nombre_completo varchar(100),
    especialidad    varchar(50),
    estado          varchar(20),
    usuario_bd      varchar(100),
    fecha_accion    datetime default getdate()
);
go

-- auditoria consultas
create table auditoria_consultas (
    auditoria_id   int identity(1,1) primary key,
    consulta_id    int,
    accion         varchar(10),
    mascota_id     int,
    veterinario_id int,
    fecha_consulta datetime,
    motivo         varchar(150),
    estado         varchar(20),
    usuario_bd     varchar(100),
    fecha_accion   datetime default getdate()
);
go

-- auditoria tratamientos
create table auditoria_tratamientos (
    auditoria_id   int identity(1,1) primary key,
    tratamiento_id int,
    accion         varchar(10),
    consulta_id    int,
    usuario_bd     varchar(100),
    fecha_accion   datetime default getdate()
);
go

-- auditoria facturas
create table auditoria_facturas (
    auditoria_id int identity(1,1) primary key,
    factura_id   int,
    accion       varchar(10),
    consulta_id  int,
    fecha        date,
    total        decimal(10,2),
    metodo_pago  varchar(30),
    usuario_bd   varchar(100),
    fecha_accion datetime default getdate()
);
go

-- tabla de errores
create table registro_errores (
    error_id      int identity(1,1) primary key,
    numero_error  int,
    mensaje_error varchar(500),
    procedimiento varchar(100),
    linea_error   int,
    usuario_bd    varchar(100),
    fecha_error   datetime default getdate()
);
go

-- trigger auditoria duenos
create trigger trg_auditoria_duenos
on duenos after insert, update, delete
as
begin
    set nocount on;
    if exists (select 1 from inserted) and not exists (select 1 from deleted)
        insert into auditoria_duenos (dueno_id, accion, nombre_completo, email, telefono, usuario_bd)
        select dueno_id, 'insert', nombre_completo, email, telefono, suser_sname() from inserted;
    if exists (select 1 from inserted) and exists (select 1 from deleted)
        insert into auditoria_duenos (dueno_id, accion, nombre_completo, email, telefono, usuario_bd)
        select dueno_id, 'update', nombre_completo, email, telefono, suser_sname() from inserted;
    if exists (select 1 from deleted) and not exists (select 1 from inserted)
        insert into auditoria_duenos (dueno_id, accion, nombre_completo, email, telefono, usuario_bd)
        select dueno_id, 'delete', nombre_completo, email, telefono, suser_sname() from deleted;
end;
go

-- trigger auditoria mascotas
create trigger trg_auditoria_mascotas
on mascotas after insert, update, delete
as
begin
    set nocount on;
    if exists (select 1 from inserted) and not exists (select 1 from deleted)
        insert into auditoria_mascotas (mascota_id, accion, nombre, especie, dueno_id, usuario_bd)
        select mascota_id, 'insert', nombre, especie, dueno_id, suser_sname() from inserted;
    if exists (select 1 from inserted) and exists (select 1 from deleted)
        insert into auditoria_mascotas (mascota_id, accion, nombre, especie, dueno_id, usuario_bd)
        select mascota_id, 'update', nombre, especie, dueno_id, suser_sname() from inserted;
    if exists (select 1 from deleted) and not exists (select 1 from inserted)
        insert into auditoria_mascotas (mascota_id, accion, nombre, especie, dueno_id, usuario_bd)
        select mascota_id, 'delete', nombre, especie, dueno_id, suser_sname() from deleted;
end;
go

-- trigger auditoria veterinarios
create trigger trg_auditoria_veterinarios
on veterinarios after insert, update, delete
as
begin
    set nocount on;
    if exists (select 1 from inserted) and not exists (select 1 from deleted)
        insert into auditoria_veterinarios (veterinario_id, accion, nombre_completo, especialidad, usuario_bd)
        select veterinario_id, 'insert', nombre_completo, especialidad, suser_sname() from inserted;
    if exists (select 1 from inserted) and exists (select 1 from deleted)
        insert into auditoria_veterinarios (veterinario_id, accion, nombre_completo, especialidad, usuario_bd)
        select veterinario_id, 'update', nombre_completo, especialidad, suser_sname() from inserted;
    if exists (select 1 from deleted) and not exists (select 1 from inserted)
        insert into auditoria_veterinarios (veterinario_id, accion, nombre_completo, especialidad, usuario_bd)
        select veterinario_id, 'delete', nombre_completo, especialidad, suser_sname() from deleted;
end;
go

-- trigger auditoria consultas
create trigger trg_auditoria_consultas
on consultas after insert, update, delete
as
begin
    set nocount on;
    if exists (select 1 from inserted) and not exists (select 1 from deleted)
        insert into auditoria_consultas (consulta_id, accion, mascota_id, veterinario_id, fecha_consulta, motivo, estado, usuario_bd)
        select consulta_id, 'insert', mascota_id, veterinario_id, fecha_consulta, motivo, estado, suser_sname() from inserted;
    if exists (select 1 from inserted) and exists (select 1 from deleted)
        insert into auditoria_consultas (consulta_id, accion, mascota_id, veterinario_id, fecha_consulta, motivo, estado, usuario_bd)
        select consulta_id, 'update', mascota_id, veterinario_id, fecha_consulta, motivo, estado, suser_sname() from inserted;
    if exists (select 1 from deleted) and not exists (select 1 from inserted)
        insert into auditoria_consultas (consulta_id, accion, mascota_id, veterinario_id, fecha_consulta, motivo, estado, usuario_bd)
        select consulta_id, 'delete', mascota_id, veterinario_id, fecha_consulta, motivo, estado, suser_sname() from deleted;
end;
go

-- trigger cambio de estado al registrar tratamiento
create trigger trg_estado_consulta
on tratamientos after insert
as
begin
    set nocount on;
    update consultas
    set estado = 'Atendida', fecha_modificacion = getdate()
    where consulta_id in (select consulta_id from inserted);
end;
go

-- trigger auditoria tratamientos
create trigger trg_auditoria_tratamientos
on tratamientos after insert, update, delete
as
begin
    set nocount on;
    if exists (select 1 from inserted) and not exists (select 1 from deleted)
        insert into auditoria_tratamientos (tratamiento_id, accion, consulta_id, usuario_bd)
        select tratamiento_id, 'insert', consulta_id, suser_sname() from inserted;
    if exists (select 1 from inserted) and exists (select 1 from deleted)
        insert into auditoria_tratamientos (tratamiento_id, accion, consulta_id, usuario_bd)
        select tratamiento_id, 'update', consulta_id, suser_sname() from inserted;
    if exists (select 1 from deleted) and not exists (select 1 from inserted)
        insert into auditoria_tratamientos (tratamiento_id, accion, consulta_id, usuario_bd)
        select tratamiento_id, 'delete', consulta_id, suser_sname() from deleted;
end;
go

-- trigger auditoria facturas
create trigger trg_auditoria_facturas
on facturas after insert, update, delete
as
begin
    set nocount on;
    if exists (select 1 from inserted) and not exists (select 1 from deleted)
        insert into auditoria_facturas (factura_id, accion, consulta_id, fecha, total, metodo_pago, usuario_bd)
        select factura_id, 'insert', consulta_id, fecha, total, metodo_pago, suser_sname() from inserted;
    if exists (select 1 from inserted) and exists (select 1 from deleted)
        insert into auditoria_facturas (factura_id, accion, consulta_id, fecha, total, metodo_pago, usuario_bd)
        select factura_id, 'update', consulta_id, fecha, total, metodo_pago, suser_sname() from inserted;
    if exists (select 1 from deleted) and not exists (select 1 from inserted)
        insert into auditoria_facturas (factura_id, accion, consulta_id, fecha, total, metodo_pago, usuario_bd)
        select factura_id, 'delete', consulta_id, fecha, total, metodo_pago, suser_sname() from deleted;
end;
go

-- procedimiento registrar dueno
create procedure sp_registrar_dueno
    @nombre_completo  varchar(100),
    @email            varchar(100),
    @telefono         varchar(20),
    @direccion        varchar(150),
    @tipo_documento   varchar(20),
    @numero_documento varchar(100)
as
begin
    set nocount on;
    begin try
        open symmetric key key_clinica decryption by certificate cer_clinica;
        insert into duenos (nombre_completo, email, telefono, direccion, tipo_documento, numero_documento)
        values (@nombre_completo, @email, @telefono, @direccion, @tipo_documento,
                encryptbykey(key_guid('key_clinica'), @numero_documento));
        close symmetric key key_clinica;
    end try
    begin catch
        if (select count(*) from sys.openkeys where key_name = 'key_clinica') > 0
            close symmetric key key_clinica;
        insert into registro_errores (numero_error, mensaje_error, procedimiento, linea_error, usuario_bd)
        values (error_number(), error_message(), 'sp_registrar_dueno', error_line(), suser_sname());
    end catch
end;
go

-- procedimiento registrar veterinario
create procedure sp_registrar_veterinario
    @nombre_completo    varchar(100),
    @especialidad       varchar(50),
    @cedula_profesional varchar(100),
    @usuario            varchar(50),
    @contrasena         varchar(100),
    @estado             varchar(20)
as
begin
    set nocount on;
    begin try
        open symmetric key key_clinica decryption by certificate cer_clinica;
        insert into veterinarios (nombre_completo, especialidad, cedula_profesional, usuario, contrasena, estado)
        values (@nombre_completo, @especialidad,
                encryptbykey(key_guid('key_clinica'), @cedula_profesional),
                @usuario,
                encryptbykey(key_guid('key_clinica'), @contrasena),
                @estado);
        close symmetric key key_clinica;
    end try
    begin catch
        if (select count(*) from sys.openkeys where key_name = 'key_clinica') > 0
            close symmetric key key_clinica;
        insert into registro_errores (numero_error, mensaje_error, procedimiento, linea_error, usuario_bd)
        values (error_number(), error_message(), 'sp_registrar_veterinario', error_line(), suser_sname());
    end catch
end;
go

-- procedimiento registrar consulta
create procedure sp_registrar_consulta
    @mascota_id     int,
    @veterinario_id int,
    @motivo         varchar(250)
as
begin
    set nocount on;
    begin try
        insert into consultas (mascota_id, veterinario_id, motivo, estado)
        values (@mascota_id, @veterinario_id, @motivo, 'Pendiente');
    end try
    begin catch
        insert into registro_errores (numero_error, mensaje_error, procedimiento, linea_error, usuario_bd)
        values (error_number(), error_message(), 'sp_registrar_consulta', error_line(), suser_sname());
    end catch
end;
go

-- procedimiento registrar tratamiento
create procedure sp_registrar_tratamiento
    @consulta_id   int,
    @diagnostico   varchar(500),
    @tratamiento   varchar(500),
    @observaciones varchar(500)
as
begin
    set nocount on;
    begin try
        open symmetric key key_clinica decryption by certificate cer_clinica;
        insert into tratamientos (consulta_id, diagnostico, tratamiento, observaciones)
        values (@consulta_id,
                encryptbykey(key_guid('key_clinica'), @diagnostico),
                encryptbykey(key_guid('key_clinica'), @tratamiento),
                encryptbykey(key_guid('key_clinica'), @observaciones));
        close symmetric key key_clinica;
    end try
    begin catch
        if (select count(*) from sys.openkeys where key_name = 'key_clinica') > 0
            close symmetric key key_clinica;
        insert into registro_errores (numero_error, mensaje_error, procedimiento, linea_error, usuario_bd)
        values (error_number(), error_message(), 'sp_registrar_tratamiento', error_line(), suser_sname());
    end catch
end;
go

-- procedimiento reporte consultas por veterinario
create procedure sp_reporte_consultas_veterinario
    @veterinario_id int
as
begin
    set nocount on;
    select
        v.nombre_completo as veterinario,
        v.especialidad,
        m.nombre          as mascota,
        m.especie,
        c.fecha_consulta,
        c.motivo,
        c.estado
    from consultas c
    inner join veterinarios v on c.veterinario_id = v.veterinario_id
    inner join mascotas m     on c.mascota_id = m.mascota_id
    where c.veterinario_id = @veterinario_id
    order by c.fecha_consulta desc;
end;
go

-- transaccion completa: consulta + tratamiento + factura
create procedure sp_proceso_completo
    @mascota_id      int,
    @veterinario_id  int,
    @motivo          varchar(250),
    @diagnostico     varchar(500),
    @tratamiento     varchar(500),
    @observaciones   varchar(500),
    @total           decimal(10,2),
    @metodo_pago     varchar(30),
    @referencia      varchar(100),
    @concepto        varchar(100),
    @cantidad        int,
    @precio_unitario decimal(10,2)
as
begin
    set nocount on;
    declare @consulta_id int;
    declare @factura_id  int;
    begin try
        begin transaction;

            insert into consultas (mascota_id, veterinario_id, motivo, estado)
            values (@mascota_id, @veterinario_id, @motivo, 'Pendiente');
            set @consulta_id = scope_identity();

            open symmetric key key_clinica decryption by certificate cer_clinica;

            insert into tratamientos (consulta_id, diagnostico, tratamiento, observaciones)
            values (@consulta_id,
                    encryptbykey(key_guid('key_clinica'), @diagnostico),
                    encryptbykey(key_guid('key_clinica'), @tratamiento),
                    encryptbykey(key_guid('key_clinica'), @observaciones));

            insert into facturas (consulta_id, total, metodo_pago, referencia_pago)
            values (@consulta_id, @total, @metodo_pago,
                    encryptbykey(key_guid('key_clinica'), @referencia));
            set @factura_id = scope_identity();

            close symmetric key key_clinica;

            insert into detalle_facturas (factura_id, concepto, cantidad, precio_unitario, subtotal)
            values (@factura_id, @concepto, @cantidad, @precio_unitario, @cantidad * @precio_unitario);

        commit transaction;
    end try
    begin catch
        rollback transaction;
        if (select count(*) from sys.openkeys where key_name = 'key_clinica') > 0
            close symmetric key key_clinica;
        insert into registro_errores (numero_error, mensaje_error, procedimiento, linea_error, usuario_bd)
        values (error_number(), error_message(), 'sp_proceso_completo', error_line(), suser_sname());
    end catch
end;
go

-- sequence para folios de factura
create sequence seq_folio_factura
    start with 1000
    increment by 1
    minvalue 1000
    maxvalue 9999
    no cycle;
go

-- pivot: consultas por mes por veterinario
create view vw_consultas_por_mes as
select *
from (
    select
        v.nombre_completo as veterinario,
        datename(month, c.fecha_consulta) as mes,
        c.consulta_id
    from consultas c
    inner join veterinarios v on c.veterinario_id = v.veterinario_id
) as origen
pivot (
    count(consulta_id)
    for mes in (
        [enero],[febrero],[marzo],[abril],[mayo],[junio],
        [julio],[agosto],[septiembre],[octubre],[noviembre],[diciembre]
    )
) as tabla_pivot;
go

-- case: clasificacion de clientes frecuentes
create view vw_clientes_frecuentes as
select
    d.nombre_completo as dueno,
    count(c.consulta_id) as total_consultas,
    case
        when count(c.consulta_id) >= 5 then 'Cliente VIP'
        when count(c.consulta_id) >= 3 then 'Cliente Frecuente'
        when count(c.consulta_id) >= 1 then 'Cliente Regular'
        else 'Sin Consultas'
    end as categoria
from duenos d
left join mascotas m  on d.dueno_id = m.dueno_id
left join consultas c on m.mascota_id = c.mascota_id
group by d.dueno_id, d.nombre_completo;
go

-- ranking: veterinarios con mas consultas
create view vw_ranking_veterinarios as
select
    rank() over (order by count(c.consulta_id) desc) as ranking,
    v.nombre_completo as veterinario,
    v.especialidad,
    count(c.consulta_id) as total_consultas
from veterinarios v
left join consultas c on v.veterinario_id = c.veterinario_id
group by v.veterinario_id, v.nombre_completo, v.especialidad;
go

-- joins completos del sistema
create view vw_sistema_completo as
select
    d.nombre_completo as dueno,
    d.email,
    m.nombre          as mascota,
    m.especie,
    m.raza,
    v.nombre_completo as veterinario,
    v.especialidad,
    c.fecha_consulta,
    c.motivo,
    c.estado          as estado_consulta,
    f.total,
    f.metodo_pago,
    df.concepto,
    df.cantidad,
    df.precio_unitario,
    df.subtotal
from consultas c
inner join mascotas m         on c.mascota_id = m.mascota_id
inner join duenos d           on m.dueno_id = d.dueno_id
inner join veterinarios v     on c.veterinario_id = v.veterinario_id
left join tratamientos t      on c.consulta_id = t.consulta_id
left join facturas f          on c.consulta_id = f.consulta_id
left join detalle_facturas df on f.factura_id = df.factura_id;
go

select table_name 
from information_schema.tables 
where table_type = 'BASE TABLE'
order by table_name;

-----------------------------------------------------------------------------------------

use ClinicaVeterinaria;
go

-- insertar duenos
exec sp_registrar_dueno
    'Carlos Lopez Mendez', 'carlos.lopez@gmail.com',
    '5551112222', 'Av. Insurgentes 100, CDMX', 'INE', 'LOMC850101HDFMMM01';

exec sp_registrar_dueno
    'Maria Garcia Ruiz', 'maria.garcia@gmail.com',
    '5552223333', 'Calle Reforma 200, CDMX', 'INE', 'GARM900215MDFRRR02';

exec sp_registrar_dueno
    'Juan Perez Torres', 'juan.perez@gmail.com',
    '5553334444', 'Blvd. Adolfo Lopez 300, CDMX', 'Pasaporte', 'PETJ780310HDFRRR03';
go

-- insertar veterinarios
exec sp_registrar_veterinario
    'Dr. Roberto Silva Mora', 'Medicina General',
    'CED-001-2020', 'rsilva', 'Vet#2024!', 'Activo';

exec sp_registrar_veterinario
    'Dra. Ana Martinez Lopez', 'Cirugia',
    'CED-002-2021', 'amartinez', 'Vet#2024!', 'Activo';

exec sp_registrar_veterinario
    'Dr. Luis Hernandez Cruz', 'Dermatologia',
    'CED-003-2022', 'lhernandez', 'Vet#2024!', 'Activo';
go

-- insertar mascotas (insert directo porque no tienen datos cifrados)
insert into mascotas (nombre, especie, raza, edad, peso, dueno_id)
values
    ('Firulais', 'Perro', 'Labrador', 3, 25.50, 1),
    ('Michi',   'Gato',  'Siames',   2,  4.20, 1),
    ('Rex',     'Perro', 'Pastor Aleman', 5, 32.00, 2),
    ('Luna',    'Gato',  'Persa',    1,  3.80, 3);
go

-- consultas individuales
exec sp_registrar_consulta 1, 1, 'Revision de rutina anual';
exec sp_registrar_consulta 2, 2, 'Perdida de apetito';
exec sp_registrar_consulta 3, 1, 'Cojera en pata trasera';
exec sp_registrar_consulta 4, 3, 'Irritacion en la piel';
go

-- tratamientos (esto automaticamente cambia estado a Atendida via trigger)
exec sp_registrar_tratamiento 1,
    'Mascota saludable sin anomalias',
    'Vitaminas orales por 30 dias',
    'Proxima revision en 6 meses';

exec sp_registrar_tratamiento 2,
    'Gastritis leve por cambio de alimento',
    'Omeprazol 5mg por 7 dias, dieta blanda',
    'Evitar cambios bruscos de alimento';

exec sp_registrar_tratamiento 3,
    'Esguince leve en articulacion posterior',
    'Reposo 2 semanas, antiinflamatorio',
    'Revisar si no mejora en 10 dias';
go

-- proceso completo: consulta + tratamiento + factura en una sola transaccion
exec sp_proceso_completo
    4, 3,
    'Dermatitis alergica',
    'Alergia por contacto con plantas',
    'Antihistaminico 10mg por 14 dias, shampoo medicado',
    'Evitar contacto con plantas del jardin',
    950.00, 'Tarjeta', 'REF-TRJ-001-2024',
    'Consulta dermatologia + medicamento', 1, 950.00;
go

-- verificar que todo quedo bien
select 'duenos'      as tabla, count(*) as registros from duenos
union all
select 'mascotas',     count(*) from mascotas
union all
select 'veterinarios', count(*) from veterinarios
union all
select 'consultas',    count(*) from consultas
union all
select 'tratamientos', count(*) from tratamientos
union all
select 'facturas',     count(*) from facturas
union all
select 'detalle_facturas', count(*) from detalle_facturas;
go

-- verificar que los datos sensibles estan cifrados
select dueno_id, nombre_completo, email, numero_documento from duenos;
go

-- verificar auditorias generadas automaticamente
select * from auditoria_duenos;
select * from auditoria_consultas;
go

-- verificar que el trigger cambio el estado a Atendida
select consulta_id, estado from consultas;
go

-- verificar datos ingresados desde la web
 select * from duenos
 select * from mascotas
 select * from consultas

 -- verificar datos de tratamientos, facturas
 select * from tratamientos
 select * from facturas
 select * from detalle_facturas

 -- verificar estados actuales
select distinct estado from consultas;