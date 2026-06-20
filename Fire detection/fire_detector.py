import cv2
import argparse
from ultralytics import YOLO

def main():
    parser = argparse.ArgumentParser(description="Fire and Smoke Detection using YOLOv8")
    parser.add_argument('--source', type=str, default='0', help='Video source: "0" for webcam, or path to a video file like "TEST-FIRE.mp4"')
    parser.add_argument('--model', type=str, default='fire_smoke_SHOU_yolov8n.pt', help='Path to the YOLOv8 model file')
    args = parser.parse_args()

    # Charger le modèle
    print(f"Chargement du modèle : {args.model}...")
    try:
        model = YOLO(args.model)
    except Exception as e:
        print(f"Erreur lors du chargement du modèle : {e}")
        return

    # Convertir la source en entier si c'est '0', '1', etc. (pour la webcam)
    source = args.source
    if source.isdigit():
        source = int(source)

    print(f"Ouverture de la source vidéo : {source}")
    cap = cv2.VideoCapture(source)

    if not cap.isOpened():
        print("Erreur : Impossible d'ouvrir la source vidéo.")
        return

    print("Appuyez sur 'q' pour quitter.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Fin du flux vidéo ou erreur de lecture.")
            break
            
        # Exécuter l'inférence YOLOv8 sur l'image
        # conf=0.25 (ou une autre valeur) peut être ajusté pour la confiance
        results = model(frame)

        # Dessiner les boîtes de détection sur l'image
        annotated_frame = results[0].plot()

        # Afficher l'image
        cv2.imshow('Detection d\'Incendie et de Fumee', annotated_frame)

        # Quitter si la touche 'q' est pressée
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Libérer les ressources
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
