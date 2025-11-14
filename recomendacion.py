import csv
import math
import heapq

datos = {}

def cargar_datos(nombre_archivo):
    with open(nombre_archivo, newline='') as archivo:
        lector_csv = csv.DictReader(archivo)
        for fila in lector_csv:
            user_id = int(fila['userId'])
            movie_id = int(fila['movieId'])
            rating = float(fila['rating'])
            if 3.0 <= rating <= 5.0:
                if user_id not in datos:
                    datos[user_id] = {}
                datos[user_id][movie_id] = rating if movie_id not in datos[user_id] else max(datos[user_id][movie_id], rating)

def distancia_manhattan(usuario1, usuario2):
    puntajes_usuario1 = datos.get(usuario1, {})
    puntajes_usuario2 = datos.get(usuario2, {})

    # Obtener las películas en común
    peliculas_comunes = set(puntajes_usuario1.keys()) & set(puntajes_usuario2.keys())

    # Calcular la suma de diferencias absolutas
    suma_absolutas = sum(abs(puntajes_usuario1[pelicula] - puntajes_usuario2[pelicula]) for pelicula in peliculas_comunes)

    # Normalizar la distancia por el número de elementos comunes
    if peliculas_comunes:
        distancia = suma_absolutas / len(peliculas_comunes)
        return distancia
    else:
        return 0

def distancia_coseno(usuario1, usuario2):
    puntajes_usuario1 = datos.get(usuario1, {})
    puntajes_usuario2 = datos.get(usuario2, {})
    peliculas_comunes = set(puntajes_usuario1.keys()) & set(puntajes_usuario2.keys())
    numerador = sum(puntajes_usuario1[pelicula] * puntajes_usuario2[pelicula] for pelicula in peliculas_comunes)
    norma_usuario1 = math.sqrt(sum(rating ** 2 for rating in puntajes_usuario1.values()))
    norma_usuario2 = math.sqrt(sum(rating ** 2 for rating in puntajes_usuario2.values()))
    if norma_usuario1 == 0 or norma_usuario2 == 0:
        return 0
    else:
        distancia = 1 - (numerador / (norma_usuario1 * norma_usuario2))
        return distancia

def distancia_pearson(usuario1, usuario2):
    puntajes_usuario1 = datos.get(usuario1, {})
    puntajes_usuario2 = datos.get(usuario2, {})
    peliculas_comunes = set(puntajes_usuario1.keys()) & set(puntajes_usuario2.keys())
    if not peliculas_comunes:
        return 0
    suma_usuario1 = sum(puntajes_usuario1[pelicula] for pelicula in peliculas_comunes)
    suma_usuario2 = sum(puntajes_usuario2[pelicula] for pelicula in peliculas_comunes)
    suma_cuadrados_usuario1 = sum(puntajes_usuario1[pelicula] ** 2 for pelicula in peliculas_comunes)
    suma_cuadrados_usuario2 = sum(puntajes_usuario2[pelicula] ** 2 for pelicula in peliculas_comunes)
    suma_productos = sum(puntajes_usuario1[pelicula] * puntajes_usuario2[pelicula] for pelicula in peliculas_comunes)
    n = len(peliculas_comunes)
    numerador = suma_productos - (suma_usuario1 * suma_usuario2 / n)
    denominador = math.sqrt((suma_cuadrados_usuario1 - (suma_usuario1 ** 2 / n)) * (suma_cuadrados_usuario2 - (suma_usuario2 ** 2 / n)))
    if denominador == 0:
        return 0
    else:
        distancia = 1 - (numerador / denominador)
        return distancia

def distancia_euclidiana(usuario1, usuario2):
    puntajes_usuario1 = datos.get(usuario1, {})
    puntajes_usuario2 = datos.get(usuario2, {})
    peliculas_comunes = set(puntajes_usuario1.keys()) & set(puntajes_usuario2.keys())

    if peliculas_comunes:
        suma_cuadrados_diferencia = sum((puntajes_usuario1[pelicula] - puntajes_usuario2[pelicula]) ** 2 for pelicula in peliculas_comunes)
        distancia = math.sqrt(suma_cuadrados_diferencia) / len(peliculas_comunes)
        return distancia
    else:
        return 0

def knn(usuario, distancia_func, num_vecinos):
    distancias = []
    for otro_usuario in datos.keys():
        if otro_usuario != usuario:
            try:
                distancia = distancia_func(usuario, otro_usuario)
                if distancia > 0:
                    heapq.heappush(distancias, (distancia, otro_usuario))
            except Exception as e:
                print(f"Error al calcular la distancia entre {usuario} y {otro_usuario}: {e}")
    vecinos_cercanos = heapq.nsmallest(num_vecinos, distancias, key=lambda x: x[0])
    vecinos_cercanos = [(distancia, usuario_id) for distancia, usuario_id in vecinos_cercanos if usuario_id in datos]
    return vecinos_cercanos

def knn_coseno(usuario, num_vecinos):
    return knn(usuario, distancia_coseno, num_vecinos)

def recomendar_peliculas(usuario):
    vecinos = knn_coseno(usuario, 10)  # Obtener los 10 vecinos más cercanos al usuario
    puntajes_usuario = datos.get(usuario, {})
    todas_peliculas = set()
    peliculas_vistas_por_vecinos = {}  # Almacena las películas vistas por los vecinos
    for vecino_distancia in vecinos:
        vecino_id = vecino_distancia[1]
        peliculas_vistas_por_vecinos[vecino_id] = set(datos.get(vecino_id, {}).keys())
    for usuario_id, puntajes in datos.items():
        if usuario_id != usuario:
            todas_peliculas.update(puntajes.keys())
    peliculas_no_vistas = todas_peliculas - set(puntajes_usuario.keys())
    recomendaciones = []
    for pelicula in peliculas_no_vistas:
        similitud_total = 0
        ponderacion_total = 0
        for vecino_distancia in vecinos:
            vecino_id = vecino_distancia[1]
            if pelicula in peliculas_vistas_por_vecinos[vecino_id]:
                similitud = vecino_distancia[0]
                similitud_total += similitud * puntajes_usuario.get(pelicula, 0)
                ponderacion_total += similitud
        if ponderacion_total > 0:
            recomendaciones.append((pelicula, similitud_total / ponderacion_total))
    recomendaciones.sort(key=lambda x: x[1], reverse=True)
    return recomendaciones[:10]

def agregar_usuario():
    usuario_id = int(input("Ingrese el ID del usuario que desea agregar: "))
    if usuario_id in datos:
        print("El usuario ya existe.")
    else:
        datos[usuario_id] = {}
        print("Usuario agregado con éxito.")

        while True:
            pelicula_id = input("Ingrese el ID de la película que desea calificar (o 'fin' para terminar): ")
            if pelicula_id == 'fin':
                break
            try:
                rating = float(input("Ingrese la calificación de la película (entre 1.0 y 5.0): "))
                if 1.0 <= rating <= 5.0:
                    datos[usuario_id][int(pelicula_id)] = rating
                else:
                    print("La calificación debe estar entre 1.0 y 5.0.")
            except ValueError:
                print("Por favor, ingrese una calificación válida.")

        print("Calificaciones agregadas con éxito.")

# Cargar datos desde el archivo CSV
cargar_datos("ratings.csv")

# Menú principal
while True:
    print("\nMENU:")
    print("1. Distancia de Manhattan")
    print("2. Distancia de Coseno")
    print("3. Distancia de Pearson")
    print("4. Distancia Euclidiana")
    print("5. Usuario mas cercano")
    print("6. Recomendar peliculas")
    print("7. Agregar usuario")
    print("8. Salir")

    opcion = input("Seleccione una opción: ")

    if opcion == "1":
        usuario1 = int(input("Ingrese el ID del primer usuario: "))
        usuario2 = int(input("Ingrese el ID del segundo usuario: "))
        print("La distancia de Manhattan entre los usuarios es:", distancia_manhattan(usuario1, usuario2))

    elif opcion == "2":
        usuario1 = int(input("Ingrese el ID del primer usuario: "))
        usuario2 = int(input("Ingrese el ID del segundo usuario: "))
        print("La distancia de Coseno entre los usuarios es:", distancia_coseno(usuario1, usuario2))

    elif opcion == "3":
        usuario1 = int(input("Ingrese el ID del primer usuario: "))
        usuario2 = int(input("Ingrese el ID del segundo usuario: "))
        print("La distancia de Pearson entre los usuarios es:", distancia_pearson(usuario1, usuario2))

    elif opcion == "4":
        usuario1 = int(input("Ingrese el ID del primer usuario: "))
        usuario2 = int(input("Ingrese el ID del segundo usuario: "))
        print("La distancia Euclidiana entre los usuarios es:", distancia_euclidiana(usuario1, usuario2))

    elif opcion == "5":
        usuario = int(input("Ingrese el ID del usuario: "))
        tipo_distancia = input("Ingrese el tipo de distancia (manhattan, pearson, coseno o euclidiana): ")
        num_vecinos = int(input("Ingrese el número de usuarios cercanos que desea: "))
        if tipo_distancia == "manhattan":
            vecinos = knn(usuario, distancia_manhattan, num_vecinos)
        elif tipo_distancia == "pearson":
            vecinos = knn(usuario, distancia_pearson, num_vecinos)
        elif tipo_distancia == "coseno":
            vecinos = knn_coseno(usuario, num_vecinos)
        elif tipo_distancia == "euclidiana":
            vecinos = knn(usuario, distancia_euclidiana, num_vecinos)
        else:
            print("Tipo de distancia no válido.")
            continue
        print(f"Los {num_vecinos} usuarios más cercanos al usuario {usuario} son:")
        for distancia, usuario_id in vecinos:
            print(f"Usuario: {usuario_id}, Distancia: {distancia}")

    elif opcion == "6":
        usuario = int(input("Ingrese el ID del usuario: "))
        recomendaciones = recomendar_peliculas(usuario)
        print("Las 10 mejores recomendaciones de películas son:")
        for pelicula, _ in recomendaciones:
            print(f"Película: {pelicula}")

    elif opcion == "7":
        agregar_usuario()

    elif opcion == "8":
        print("Hasta pronto chacalito")
        break

    else:
        print("Opción no válida. Por favor, seleccione una opción válida.")
