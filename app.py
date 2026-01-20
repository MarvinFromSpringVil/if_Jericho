from flask import Flask, render_template, request, jsonify
import os
import cv2
import numpy as np
import logging
import time

app = Flask(__name__)

logging.basicConfig(level=logging.DEBUG)

@app.route('/')
def gallery():
    image_folder = os.path.join('static', 'images')
    images = [f for f in os.listdir(image_folder) if f.endswith(('.png', '.jpg', '.jpeg', '.gif'))]
    app.logger.debug(f"Loaded images: {images}")
    return render_template('index.html', images=images)

@app.route('/process', methods=['POST'])
def process_image():
    image_name = request.form.get('image_name')
    if not image_name:
        app.logger.error("No image_name provided")
        return jsonify({'error': '이미지를 선택하세요'}), 400

    # 이미지 경로
    input_path = os.path.join('static', 'images', image_name)
    result_path = os.path.join('static', 'results', image_name) 

    output_folder = os.path.join('static', 'processed')
    os.makedirs(output_folder, exist_ok=True)
    output_path = os.path.join(output_folder, f'flipped_{image_name}')

    app.logger.debug(f"Input path: {input_path}")
    app.logger.debug(f"Output path: {output_path}")
    
    try:
        img = cv2.imread(input_path)
        if img is None:
            app.logger.error(f"Failed to load image: {input_path}")
            return jsonify({'error': '이미지 로드 실패'}), 500
        time.sleep(1.5)
        result_image = cv2.imread(result_path)
        
        cv2.imwrite(output_path, result_image)
        app.logger.debug(f"Image processed and saved to: {output_path}")

        # 클라이언트에 반환할 URL
        processed_url = f'processed/flipped_{image_name}'
        return jsonify({'processed_image': processed_url})
    except Exception as e:
        app.logger.error(f"Error processing image: {str(e)}")
        return jsonify({'error': f'이미지 처리 중 오류: {str(e)}'}), 500

if __name__ == '__main__':
    port = int(os.getenv("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
