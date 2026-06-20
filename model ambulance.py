import cv2
from ultralytics import YOLO
import time

def process_video(video_path, output_path="output_detection.mp4", model_path="yolov8n.pt"):
    # 1. Chargement du modèle YOLO
    print(f"[INFO] Chargement du modèle {model_path}...")
    model = YOLO(model_path)

    # 2. Ouverture du flux vidéo
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[ERREUR] Impossible d'ouvrir la vidéo : {video_path}")
        return

    # Récupération des propriétés de la vidéo pour le rendu final
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"[INFO] Vidéo chargée : {frame_width}x{frame_height} @ {fps} FPS ({total_frames} frames totales)")

    # 3. Initialisation du Writer pour sauvegarder la vidéo traitée
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (frame_width, frame_height))

    frame_count = 0
    start_time = time.time()

    # 4. Boucle de traitement du flux (Pipeline)
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break  # Fin de la vidéo

        frame_count += 1

        # Inférence avec YOLO sur la frame actuelle
        # On utilise stream=True pour une gestion efficace de la mémoire (générateur)
        results = model(frame, stream=True)

        for r in results:
            boxes = r.boxes
            for box in boxes:
                # Récupérer les coordonnées de la boîte
                x1, y1, x2, y2 = box.xyxy[0]
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)

                # Récupérer l'ID de la classe et le score de confiance
                cls = int(box.cls[0])
                conf = float(box.conf[0])

                # [LOGIQUE DE FILTRAGE] 
                # Si tu utilises YOLOv8 de base, on regarde les véhicules (2: car, 5: bus, 7: truck)
                # Si tu as ton modèle personnalisé entraîné sur les ambulances, remplace par l'ID de ton choix (ex: cls == 0)
                if conf > 0.40: # Seuil de confiance à 40%
                    
                    # Pour l'exemple avec le modèle de base, on affiche le nom générique
                    label = f"{model.names[cls]} {conf:.2f}"
                    
                    # Dessiner la boîte de collision (Bounding Box)
                    # Vert pour la détection (B, G, R) -> (0, 255, 0)
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                    
                    # Ajouter le label au-dessus de la boîte
                    cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                                0.6, (0, 255, 0), 2, cv2.LINE_AA)

        # Écrire la frame modifiée dans le fichier de sortie
        out.write(frame)

        # Afficher la progression dans la console (Utile pour le monitoring du pipeline)
        if frame_count % 30 == 0:
            current_fps = frame_count / (time.time() - start_time)
            print(f"[PROGRES] Frame {frame_count}/{total_frames} traitée. Vitesse : {current_fps:.2f} FPS")

    # 5. Nettoyage des ressources (Data Engineering Clean-up)
    cap.release()
    out.release()
    cv2.destroyAllWindows()
    
    duration = time.time() - start_time
    print(f"[SUCCÈS] Traitement terminé en {duration:.2f} secondes.")
    print(f"[INFO] Vidéo finale sauvegardée sous : {output_path}")

if __name__ == "__main__":
    # Remplace par le chemin de ta vidéo de test
    VIDEO_SOURCE = "test_traffic.mp4" 
    
    # Si tu as déjà entraîné ton modèle personnalisé pour l'ambulance, mets son chemin ici :
    # MODEL_SOURCE = "runs/detect/train/weights/best.pt"
    MODEL_SOURCE = "yolov8n.pt" 

    process_video(video_path=VIDEO_SOURCE, model_path=MODEL_SOURCE)