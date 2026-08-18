from flask import Flask, render_template, request

app = Flask(__name__)

MAPA_HEX = {
    0: "0", 1: "1", 2: "2", 3: "3",
    4: "4", 5: "5", 6: "6", 7: "7",
    8: "8", 9: "9", 10: "A", 11: "B",
    12: "C", 13: "D", 14: "E", 15: "F"
}

VALORES_HEX = {
    "0": 0, "1": 1, "2": 2, "3": 3,
    "4": 4, "5": 5, "6": 6, "7": 7,
    "8": 8, "9": 9, "A": 10, "B": 11,
    "C": 12, "D": 13, "E": 14, "F": 15
}

BASES = {
    "binario": 2,
    "octal": 8,
    "decimal": 10,
    "hexadecimal": 16
}

BITS = {
    "8": 8,
    "16": 16,
    "32": 32,
    "64": 64
}


def a_decimal(numero, base):
    numero = numero.upper().strip()

    total = 0
    posicion = 0

    for digito in numero[::-1]:

        if digito.isdigit():
            valor = int(digito)
        else:
            valor = VALORES_HEX.get(digito, -1)

        if valor < 0 or valor >= base:
            raise ValueError(
                "El número contiene un dígito que no pertenece a la base seleccionada."
            )

        total += valor * (base ** posicion)
        posicion += 1

    return total


def desde_decimal(numero, base):

    if numero == 0:
        return "0"

    residuos = []
    valor = numero

    while valor > 0:
        residuo = valor % base
        residuos.append(MAPA_HEX[residuo])
        valor = valor // base

    resultado = ""

    for digito in residuos[::-1]:
        resultado += digito

    return resultado


def padding(numero, base, bits):

    if base == 2:
        longitud = bits

    elif base == 8:
        longitud = (bits + 2) // 3

    elif base == 16:
        longitud = (bits + 3) // 4

    else:
        return numero

    return numero.zfill(longitud)


def conversiones(valor_decimal, bits):

    return {
        "binario": padding(
            desde_decimal(valor_decimal, 2),
            2,
            bits
        ),

        "octal": padding(
            desde_decimal(valor_decimal, 8),
            8,
            bits
        ),

        "decimal": str(valor_decimal),

        "hexadecimal": padding(
            desde_decimal(valor_decimal, 16),
            16,
            bits
        )
    }


def validar_binario(cadena):

    for caracter in cadena:
        if caracter not in "01":
            return False

    return True


def alu(entrada_a, entrada_b, operacion):

    a = entrada_a.strip()
    b = entrada_b.strip()

    if not a or not b:
        raise ValueError("Debes ingresar los dos registros.")

    if not validar_binario(a) or not validar_binario(b):
        raise ValueError(
            "Los registros de la ALU solamente pueden contener 0 y 1."
        )

    if len(a) != len(b):
        raise ValueError(
            "Los dos registros deben tener la misma cantidad de bits."
        )

    resultado = ""

    for i in range(len(a)):

        x = a[i]
        y = b[i]

        if operacion == "AND":

            if x == "1" and y == "1":
                resultado += "1"
            else:
                resultado += "0"

        elif operacion == "OR":

            if x == "1" or y == "1":
                resultado += "1"
            else:
                resultado += "0"

        elif operacion == "XOR":

            if x != y:
                resultado += "1"
            else:
                resultado += "0"

    return resultado


@app.route("/", methods=["GET", "POST"])
def index():

    resultado = None
    error = None

    if request.method == "POST":

        numero = request.form.get("numero", "").strip()
        base_nombre = request.form.get("base", "decimal")
        bits_nombre = request.form.get("bits", "8")

        try:

            if not numero:
                raise ValueError("Ingresa un número.")

            if numero.startswith("-"):
                raise ValueError(
                    "No se permiten números negativos."
                )

            base = BASES[base_nombre]
            bits = BITS[bits_nombre]

            valor_decimal = a_decimal(numero, base)

            maximo = (2 ** bits) - 1

            if valor_decimal > maximo:
                raise OverflowError(
                    f"Overflow / Desbordamiento de Registro. "
                    f"El máximo para {bits} bits es {maximo}."
                )

            resultado = conversiones(
                valor_decimal,
                bits
            )

        except (ValueError, OverflowError) as e:

            error = str(e)

    return render_template(
        "index.html",
        resultado=resultado,
        error=error
    )


@app.route("/alu", methods=["POST"])
def procesar_alu():

    a = request.form.get("alu_a", "").strip()
    b = request.form.get("alu_b", "").strip()
    operacion = request.form.get("operacion", "AND")

    error = None
    alu_resultado = None

    try:

        alu_resultado = alu(
            a,
            b,
            operacion
        )

    except ValueError as e:

        error = str(e)

    return render_template(
        "index.html",
        resultado=None,
        error=error,
        alu_resultado=alu_resultado,
        alu_a=a,
        alu_b=b,
        operacion=operacion
    )


if __name__ == "__main__":
    app.run(debug=True)