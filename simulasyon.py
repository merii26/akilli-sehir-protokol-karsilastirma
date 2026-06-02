import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
import numpy as np
import matplotlib.animation as animation

# --- AYARLAR ---
AMBULANCE_FILE = 'ambulance.jpeg'
KAZA_FILE = 'kaza.jpeg'
SOURCE = [10, 50]
SINK = [90, 50]

def create_advanced_sim():
    # Modern Karanlık Tema
    plt.style.use('dark_background')
    fig = plt.figure(figsize=(16, 9))
    fig.canvas.manager.set_window_title('AKILLI ŞEHİR SİSTEMLERİ: SPEED vs DIRECTED DIFFUSION')

    # Paneller
    ax1 = plt.subplot2grid((2, 2), (0, 0)) # SPEED Simülasyon
    ax2 = plt.subplot2grid((2, 2), (0, 1)) # DD Simülasyon
    ax3 = plt.subplot2grid((2, 2), (1, 0)) # Enerji Grafiği
    ax4 = plt.subplot2grid((2, 2), (1, 1)) # Gecikme Grafiği

    # Görselleri Yükle
    try:
        amb_img = mpimg.imread(AMBULANCE_FILE)
        kaza_img = mpimg.imread(KAZA_FILE)
    except FileNotFoundError:
        print("HATA: ambulance.jpeg veya kaza.jpeg dosyaları bulunamadı! Lütfen dosyaların kodla aynı klasörde olduğuna emin ol.")
        return

    # Görsel Yerleştirme Fonksiyonu
    def place_image(ax, img, pos, zoom_val):
        imagebox = OffsetImage(img, zoom=zoom_val)
        ab = AnnotationBbox(imagebox, pos, frameon=False)
        ax.add_artist(ab)
        return ab

    # Trafik Noktaları (Her iki panel için aynı trafik ağı)
    np.random.seed(42) # Noktalar aynı kalsın diye sabit seed
    traffic_x = np.random.randint(15, 85, 30)
    traffic_y = np.random.randint(40, 60, 30)
    
    # Trafiği her iki tarafa da ekle
    ax1.scatter(traffic_x, traffic_y, c='gray', s=15, alpha=0.5, label='Trafik (Yoğunluk)')
    ax2.scatter(traffic_x, traffic_y, c='gray', s=15, alpha=0.5, label='Trafik (Yoğunluk)')

    # SPEED İçin Alternatif Rota Çizgisi (Görsel Zenginlik İçin Kesikli Çizgi)
    x_path = np.linspace(SOURCE[0], SINK[0], 100)
    # Trafiğin üstünden atlamak için sinüs dalgası şeklinde kavisli bir yol (y maksimum 80'e çıkar)
    y_path = 50 + 30 * np.sin(np.pi * (x_path - SOURCE[0]) / (SINK[0] - SOURCE[0]))
    ax1.plot(x_path, y_path, color='#00f2ff', linestyle='--', alpha=0.3, label='Hesaplanan Rota')

    # Resimleri Yerleştir
    amb_speed = place_image(ax1, amb_img, SOURCE, 0.08)
    amb_dd = place_image(ax2, amb_img, SOURCE, 0.08)
    place_image(ax1, kaza_img, SINK, 0.1)
    place_image(ax2, kaza_img, SINK, 0.1)

    # Tasarım Düzenlemeleri
    for ax, title, color in zip([ax1, ax2], 
                                ["PROTOKOL: SPEED (Gecikme Duyarlı)", "PROTOKOL: Directed Diffusion (Veri Odaklı)"],
                                ["#00f2ff", "#ff4d4d"]):
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.set_title(title, color=color, fontweight='bold', pad=20)
        ax.scatter(SOURCE[0], SOURCE[1], c='lime', s=100, marker='o', label='Başlangıç')
        ax.grid(color='#1a1a1a', linestyle='--')
        ax.legend(loc='lower right', fontsize=8, framealpha=0.2)

    # Metin Etiketleri
    time_text_speed = ax1.text(35, 10, '', color='#00f2ff', fontsize=12, fontweight='bold', bbox=dict(facecolor='black', alpha=0.5))
    time_text_dd = ax2.text(35, 10, '', color='#ff4d4d', fontsize=12, fontweight='bold', bbox=dict(facecolor='black', alpha=0.5))

    # Veri Saklama
    data = {
        's_pos': SOURCE[0], 'd_pos': SOURCE[0],
        's_time': 0, 'd_time': 0,
        's_energy': 0, 'd_energy': 0,
        's_done': False, 'd_done': False
    }

    def update(frame):
        # --- SPEED HESAPLAMA (Trafiği Aşarak Hızlı Gider) ---
        if not data['s_done']:
            data['s_pos'] += 2.5  # Hızlı ilerler
            data['s_time'] += 1.0 # Zaman normal akar
            data['s_energy'] += 0.5 # Enerji verimli
            
            # Kavisli yoldaki Y koordinatını hesapla
            current_y = 50 + 30 * np.sin(np.pi * (data['s_pos'] - SOURCE[0]) / (SINK[0] - SOURCE[0]))
            
            if data['s_pos'] >= SINK[0]:
                data['s_pos'] = SINK[0]
                current_y = SINK[1]
                data['s_done'] = True
                
            amb_speed.xybox = (data['s_pos'], current_y)
        
        # --- DIRECTED DIFFUSION HESAPLAMA (Trafikte Takılır) ---
        if not data['d_done']:
            # DD trafiğin içinde düz gitmeye çalışır ama sekerek yavaşlar
            jump = np.random.choice([0, 0.4, 1.2]) 
            data['d_pos'] += jump
            data['d_time'] += 1.0 
            data['d_energy'] += 0.7 
            
            # Trafikteki sarsıntı (hedef 50 çizgisi etrafında sekme)
            offset_y = np.random.uniform(-2.5, 2.5)
            
            if data['d_pos'] >= SINK[0]:
                data['d_pos'] = SINK[0]
                offset_y = 0
                data['d_done'] = True
                
            amb_dd.xybox = (data['d_pos'], SOURCE[1] + offset_y)

        # Metin Güncelleme
        time_text_speed.set_text(f"GECİKME: {data['s_time']:.1f} ms")
        time_text_dd.set_text(f"GECİKME: {data['d_time']:.1f} ms")

        # --- GRAFİKLERİ GÜNCELLE ---
        ax3.clear()
        ax3.set_title("TOPLAM ENERJİ TÜKETİMİ (Joule)", color='white')
        ax3.bar(['SPEED', 'Directed Diffusion'], [data['s_energy'], data['d_energy']], color=['#00f2ff', '#ff4d4d'])
        ax3.set_ylim(0, 150) # Sabit Ölçek

        ax4.clear()
        ax4.set_title("UÇTAN UCA GECİKME VERİSİ (ms)", color='white')
        ax4.bar(['SPEED', 'Directed Diffusion'], [data['s_time'], data['d_time']], color=['#00f2ff', '#ff4d4d'])
        ax4.set_ylim(0, 150) # Sabit Ölçek

        return amb_speed, amb_dd, time_text_speed, time_text_dd

    ani = animation.FuncAnimation(fig, update, frames=200, interval=50, blit=False)
    plt.tight_layout(pad=3.0)
    plt.show()

if __name__ == "__main__":
    create_advanced_sim()