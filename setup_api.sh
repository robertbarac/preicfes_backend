#!/bin/bash
# Script de comandos para configurar y probar la API REST
# Ejecutar desde: ~/proyectos_personales/preicfes/backend

echo "======================================"
echo "  API REST PreICFES - Setup Script"
echo "======================================"
echo ""

# 1. Instalar dependencias
echo "📦 Instalando dependencias..."
pip install -r requirements.txt

echo ""
echo "✅ Dependencias instaladas"
echo ""

# 2. Migraciones
echo "🔄 Aplicando migraciones..."
python manage.py makemigrations
python manage.py migrate

echo ""
echo "✅ Migraciones aplicadas"
echo ""

# 3. Verificar proyecto
echo "🔍 Verificando configuración..."
python manage.py check

echo ""
echo "✅ Configuración verificada"
echo ""

echo "======================================"
echo "  🎉 Setup completado exitosamente!"
echo "======================================"
echo ""
echo "Para iniciar el servidor:"
echo "  python manage.py runserver"
echo ""
echo "Documentación API:"
echo "  Swagger UI: http://localhost:8000/api/docs/"
echo "  ReDoc:      http://localhost:8000/api/redoc/"
echo ""
