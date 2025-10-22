import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import time
import pandas as pd
st.set_page_config(page_title=" Physics Simulator", page_icon="🚀", layout="wide")
G = 9.8
def euler_step(state, dt, derivs):
    return state + dt * derivs(state)
def simulate_falling(y0, v0, dt, t_max=10.0):
    state = np.array([y0, v0, 0.0], dtype=float)
    times, ys, vs = [0.0], [y0], [v0]
    
    def deriv(s):
        return np.array([s[1], -G, 1.0], dtype=float)

    while state[2] < t_max and state[0] >= 0:
        state = euler_step(state, dt, deriv)
        times.append(state[2])
        ys.append(state[0])
        vs.append(state[1])
        if len(times) > 20000:
            break
    return np.array(times), np.array(ys), np.array(vs)

def simulate_projectile(x0, vx0, y0, vy0, dt, t_max=20.0):
    state = np.array([x0, vx0, y0, vy0, 0.0], dtype=float)
    ts, xs, ys, vxs, vys = [0.0], [x0], [y0], [vx0], [vy0]

    def deriv(s):
        return np.array([s[1], 0.0, s[3], -G, 1.0], dtype=float)

    while state[4] < t_max and state[2] >= 0:
        state = euler_step(state, dt, deriv)
        ts.append(state[4])
        xs.append(state[0])
        ys.append(state[2])
        vxs.append(state[1])
        vys.append(state[3])
        if len(ts) > 20000:
            break
    return np.array(ts), np.array(xs), np.array(ys), np.array(vxs), np.array(vys)
# UI with styling
st.markdown("""
<style>
.main-header {font-size: 2.5rem; color: #1f77b4; text-align: center;}
.metric-card {background: #f0f2f6; padding: 1rem; border-radius: 8px; border-left: 4px solid #1f77b4;}
</style>
""", unsafe_allow_html=True)
st.markdown('<h1 class="main-header">🚀Physics Simulator</h1>', unsafe_allow_html=True)
st.write("🎯 Interactive simulations with real-time analysis and export")
#sidebar controls
st.sidebar.markdown("## 🎮 Controls")
sim = st.sidebar.selectbox("🔬 Simulation", ("🪨 Falling Particle", "🎯 Projectile Motion"))
# Presets
preset = st.sidebar.selectbox("📋 Presets", ("Custom", "🎯 Accurate", "⚡ Fast", "🔬 Research"))
if preset == "🎯 Accurate": dt_val, tmax_val = 0.001, 10.0
elif preset == "⚡ Fast": dt_val, tmax_val = 0.05, 10.0
elif preset == "🔬 Research": dt_val, tmax_val = 0.0001, 5.0
else: dt_val, tmax_val = 0.01, 10.0
dt = st.sidebar.number_input("⏱️ Time step (s)", value=dt_val, format="%.6f")
tmax = st.sidebar.number_input("🕐 Max time (s)", value=tmax_val)
#options
with st.sidebar.expander("🔧 Advanced"):
    show_animation = st.checkbox("🎬 Animation", value=False)
    export_data = st.checkbox("💾 Export Data", value=False)
    compare_mode = st.checkbox("📊 Compare Results", value=False)
if sim == "⚠ Falling Particle":
    st.header("⚠ Falling Particle Simulation")
    
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        y0 = st.number_input("📏 Initial Height (m)", value=10.0, help="Starting height above ground")
        v0 = st.number_input("⬆️ Initial Velocity (m/s)", value=0.0, help="Positive = upward")
    with col2:
        st.metric("🌍 Gravity", "9.8 m/s²")
        st.metric("🔢 Method", "Euler")
    with col3:
        run_btn = st.button("🚀 Run Simulation", type="primary")
    
    if run_btn:
        with st.spinner("🔄 Simulating..."):
            ts, ys, vs = simulate_falling(y0, v0, dt, tmax)
        
        # Results
        col1, col2, col3, col4 = st.columns(4)
        with col1: st.metric("⏱️ Flight Time", f"{ts[-1]:.2f} s")
        with col2: st.metric("📏 Max Height", f"{max(ys):.2f} m")
        with col3: st.metric("🏃 Final Speed", f"{abs(vs[-1]):.2f} m/s")
        with col4: st.metric("📊 Data Points", len(ts))
        # plots
        col1, col2 = st.columns(2)
        with col1:
            fig1, ax1 = plt.subplots(figsize=(8, 6))
            ax1.plot(ts, ys, 'b-', linewidth=3, alpha=0.8)
            ax1.fill_between(ts, ys, alpha=0.3)
            ax1.set_xlabel("Time (s)", fontsize=12)
            ax1.set_ylabel("Height (m)", fontsize=12)
            ax1.set_title("📈 Position vs Time", fontsize=14, fontweight='bold')
            ax1.grid(True, alpha=0.3)
            st.pyplot(fig1)
        with col2:
            fig2, ax2 = plt.subplots(figsize=(8, 6))
            ax2.plot(ts, vs, 'r-', linewidth=3, alpha=0.8)
            ax2.fill_between(ts, vs, alpha=0.3, color='red')
            ax2.set_xlabel("Time (s)", fontsize=12)
            ax2.set_ylabel("Velocity (m/s)", fontsize=12)
            ax2.set_title("🏃 Velocity vs Time", fontsize=14, fontweight='bold')
            ax2.grid(True, alpha=0.3)
            st.pyplot(fig2)
        # Animation
        if show_animation:
            st.subheader("🎬 Animation")
            placeholder = st.empty()
            fig_anim, ax_anim = plt.subplots(figsize=(6, 8))
            ax_anim.set_xlim(-1, 1)
            ax_anim.set_ylim(0, max(ys)+1)
            ball, = ax_anim.plot([0], [ys[0]], "o", markersize=15, color='red')
            ax_anim.axhline(y=0, color='brown', linewidth=3)
            ax_anim.set_ylabel("Height (m)")
            ax_anim.set_title("🪨 Falling Particle")
            for i in range(0, len(ts), max(1, len(ts)//50)):
                ball.set_data([0], [ys[i]])
                ax_anim.set_title(f"🪨 t={ts[i]:.2f}s | y={ys[i]:.2f}m")
                placeholder.pyplot(fig_anim)
                time.sleep(0.05)
            placeholder.empty()
         #export
        if export_data:
            df = pd.DataFrame({'Time (s)': ts, 'Position (m)': ys, 'Velocity (m/s)': vs})
            st.download_button("💾 Download CSV", df.to_csv(index=False), "falling_particle.csv", "text/csv")
elif sim == "🎯 Projectile Motion":
    st.header("🎯 Projectile Motion Simulation")
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        st.markdown("### 📍 Launch Position")
        x0 = st.number_input("➡️ Initial x (m)", value=0.0)
        y0 = st.number_input("⬆️ Initial y (m)", value=0.0)
    with col2:
        st.markdown("### 🚀 Launch Velocity")
        vx0 = st.number_input("➡️ Velocity x (m/s)", value=10.0)
        vy0 = st.number_input("⬆️ Velocity y (m/s)", value=10.0)
        speed = np.sqrt(vx0**2 + vy0**2)
        angle = np.degrees(np.arctan2(vy0, vx0))
        st.metric("⚡ Launch Speed", f"{speed:.1f} m/s")
        st.metric("📐 Launch Angle", f"{angle:.1f}°")
    with col3:
        st.markdown("### 🎮 Control")
        launch_btn = st.button("🚀 Launch", type="primary")
    if launch_btn:
        with st.spinner("🔄 Calculating trajectory..."):
            ts, xs, ys, vxs, vys = simulate_projectile(x0, vx0, y0, vy0, dt, tmax)
        
        #  metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1: st.metric(" Flight Time", f"{ts[-1]:.2f} s")
        with col2: st.metric(" Range", f"{xs[-1]:.2f} m")
        with col3: st.metric(" Max Height", f"{max(ys):.2f} m")
        with col4: 
            final_speed = np.sqrt(vxs[-1]**2 + vys[-1]**2)
            st.metric(" Impact Speed", f"{final_speed:.2f} m/s")
        with col5: st.metric("📊 Data Points", len(ts))
        #trajectory plot
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.plot(xs, ys, 'b-', linewidth=3, alpha=0.8, label='Trajectory')
        ax.scatter(xs[::len(xs)//20], ys[::len(xs)//20], c=ts[::len(xs)//20], cmap='viridis', s=50, alpha=0.7)
        ax.plot(x0, y0, 'go', markersize=12, label='🚀 Launch')
        ax.plot(xs[-1], ys[-1], 'ro', markersize=12, label='🎯 Impact')
        ax.axhline(y=0, color='brown', linewidth=3, alpha=0.7, label='Ground')
        ax.set_xlabel("Distance (m)", fontsize=12)
        ax.set_ylabel("Height (m)", fontsize=12)
        ax.set_title("🎯 Projectile Trajectory", fontsize=16, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        ax.set_aspect('equal')
        st.pyplot(fig)
        # Velocity analysis
        col1, col2 = st.columns(2)
        with col1:
            fig_vx, ax_vx = plt.subplots()
            ax_vx.plot(ts, vxs, 'g-', linewidth=2)
            ax_vx.set_title("➡️ Horizontal Velocity")
            ax_vx.set_xlabel("Time (s)")
            ax_vx.set_ylabel("vx (m/s)")
            ax_vx.grid(True)
            st.pyplot(fig_vx)
        with col2:
            fig_vy, ax_vy = plt.subplots()
            ax_vy.plot(ts, vys, 'm-', linewidth=2)
            ax_vy.set_title("⬆️ Vertical Velocity")
            ax_vy.set_xlabel("Time (s)")
            ax_vy.set_ylabel("vy (m/s)")
            ax_vy.grid(True)
            st.pyplot(fig_vy)
        # Animation
        if show_animation:
            st.subheader("🎬 Trajectory Animation")
            placeholder = st.empty()
            fig_anim, ax_anim = plt.subplots(figsize=(10, 6))
            ax_anim.set_xlim(min(xs)-1, max(xs)+1)
            ax_anim.set_ylim(0, max(ys)+1)
            trajectory, = ax_anim.plot([], [], 'b--', alpha=0.5)
            projectile, = ax_anim.plot([], [], 'o', markersize=10, color='red')
            ax_anim.axhline(y=0, color='brown', linewidth=2)
            ax_anim.set_xlabel("Distance (m)")
            ax_anim.set_ylabel("Height (m)")
            for i in range(0, len(ts), max(1, len(ts)//50)):
                trajectory.set_data(xs[:i+1], ys[:i+1])
                projectile.set_data([xs[i]], [ys[i]])
                ax_anim.set_title(f"🎯 t={ts[i]:.2f}s | x={xs[i]:.1f}m | y={ys[i]:.1f}m")
                placeholder.pyplot(fig_anim)
                time.sleep(0.05)
            placeholder.empty()
        # Data export
        if export_data:
            df = pd.DataFrame({
                'Time (s)': ts, 'X (m)': xs, 'Y (m)': ys, 
                'Vx (m/s)': vxs, 'Vy (m/s)': vys
            })
            st.download_button("💾 Download CSV", df.to_csv(index=False), "projectile_motion.csv", "text/csv")
# footer
st.markdown("---")
st.markdown("## 📚 Technical Info")
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("""
    ### 🔬 Method
    - **Integration**: Explicit Euler
    - **Order**: First-order O(dt)
    - **Stability**: Conditional
    """)
with col2:
    st.markdown("""
    ### ⚡ Performance
    - Smaller dt = Higher accuracy
    - Use presets for balance
    - Export data for analysis
    """)
with col3:
    st.markdown("""
    ### 🚀 Features
    - Real-time visualization
    - Interactive animations
    - Data export (CSV)
    """)
st.markdown("---")
st.markdown("<div style='text-align: center; color: #666;'>🚀 Physics Simulator | Built with Streamlit</div>", unsafe_allow_html=True)