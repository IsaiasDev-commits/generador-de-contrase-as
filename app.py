from flask import Flask, render_template, request, jsonify
import secrets
import string

app = Flask(__name__)

def generar_contraseña_segura(longitud=12, mayusculas=True, minusculas=True, numeros=True, especiales=True):
    """Genera una contraseña segura"""
    caracteres = ""
    
    if minusculas:
        caracteres += string.ascii_lowercase
    if mayusculas:
        caracteres += string.ascii_uppercase
    if numeros:
        caracteres += string.digits
    if especiales:
        caracteres += "!@#$%&*+-=?"
    
    # Si no hay caracteres, usar todos
    if not caracteres:
        caracteres = string.ascii_letters + string.digits + "!@#$%&*"
    
    # Generar contraseña segura
    contraseña = ''.join(secrets.choice(caracteres) for _ in range(longitud))
    return contraseña

def evaluar_fortaleza(contraseña):
    """Evalúa qué tan fuerte es la contraseña"""
    tiene_minus = any(c.islower() for c in contraseña)
    tiene_mayus = any(c.isupper() for c in contraseña)
    tiene_nums = any(c.isdigit() for c in contraseña)
    tiene_esp = any(not c.isalnum() for c in contraseña)
    
    criterios = sum([tiene_minus, tiene_mayus, tiene_nums, tiene_esp])
    longitud = len(contraseña)
    
    if longitud >= 16 and criterios == 4:
        return "🔥 Muy Fuerte", "success"
    elif longitud >= 12 and criterios >= 3:
        return "✅ Fuerte", "info"
    elif longitud >= 10 and criterios >= 2:
        return "⚠️ Moderada", "warning"
    else:
        return "❌ Débil", "danger"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generar', methods=['POST'])
def generar():
    try:
        data = request.get_json()
        
        longitud = int(data.get('longitud', 12))
        mayusculas = data.get('mayusculas', True)
        minusculas = data.get('minusculas', True)
        numeros = data.get('numeros', True)
        especiales = data.get('especiales', True)
        
        # Validaciones
        if longitud < 8 or longitud > 32:
            return jsonify({'error': 'La longitud debe ser entre 8 y 32'}), 400
        
        if not any([mayusculas, minusculas, numeros, especiales]):
            return jsonify({'error': 'Debes seleccionar al menos un tipo de carácter'}), 400
        
        # Generar contraseña
        contraseña = generar_contraseña_segura(
            longitud=longitud,
            mayusculas=mayusculas,
            minusculas=minusculas,
            numeros=numeros,
            especiales=especiales
        )
        
        
        fortaleza, nivel = evaluar_fortaleza(contraseña)
        
        return jsonify({
            'contraseña': contraseña,
            'longitud': longitud,
            'fortaleza': fortaleza,
            'nivel': nivel
        })
        
    except Exception as e:
        return jsonify({'error': 'Error al generar la contraseña'}), 500

@app.route('/multiple', methods=['POST'])
def generar_multiple():
    try:
        data = request.get_json()
        
        cantidad = int(data.get('cantidad', 5))
        longitud = int(data.get('longitud', 12))
        mayusculas = data.get('mayusculas', True)
        minusculas = data.get('minusculas', True)
        numeros = data.get('numeros', True)
        especiales = data.get('especiales', True)
        
        # Validaciones
        if cantidad < 1 or cantidad > 10:
            return jsonify({'error': 'La cantidad debe ser entre 1 y 10'}), 400
        
        
        contraseñas = []
        for i in range(cantidad):
            contraseña = generar_contraseña_segura(
                longitud=longitud,
                mayusculas=mayusculas,
                minusculas=minusculas,
                numeros=numeros,
                especiales=especiales
            )
            
            fortaleza, nivel = evaluar_fortaleza(contraseña)
            
            contraseñas.append({
                'id': i + 1,
                'contraseña': contraseña,
                'fortaleza': fortaleza,
                'nivel': nivel
            })
        
        return jsonify({
            'contraseñas': contraseñas,
            'cantidad': cantidad,
            'longitud': longitud
        })
        
    except Exception as e:
        return jsonify({'error': 'Error al generar las contraseñas'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)