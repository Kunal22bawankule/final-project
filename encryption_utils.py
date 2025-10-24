import numpy as np
import cv2
import math
from scipy.integrate import solve_ivp

def double_pendulum_chaos(t_max, dt, theta1, theta2, p1, p2, m1=1.0, m2=1.0, L1=1.0, L2=1.0, g=9.81):
    t = np.arange(0, t_max, dt)
    def equations(t, y):
        theta1, theta2, p1, p2 = y
        delta = theta2 - theta1
        den1 = (m1 + m2) * L1 - m2 * L1 * math.cos(delta) ** 2
        den2 = (L2 / L1) * den1
        dydt = [
            (p1 * L2 - p2 * L1 * math.cos(delta)) / (L1 * den1),
            (p2 * (m1 + m2) * L1 - p1 * m2 * L2 * math.cos(delta)) / (L2 * den2),
            -(m1 + m2) * g * L1 * math.sin(theta1) - math.sin(delta) * (p1 * p2 * math.sin(delta) / den1) +
            m2 * L2 * (p2 / L2) ** 2 * math.sin(delta) / den1,
            m2 * g * L2 * math.sin(theta2) + math.sin(delta) * (p1 * p2 * math.sin(delta) / den2) -
            (m1 + m2) * L1 * (p1 / L1) ** 2 * math.sin(delta) / den2,
        ]
        return dydt
    y0 = [theta1, theta2, p1, p2]
    solution = solve_ivp(equations, [0, t_max], y0, t_eval=t)
    chaotic_values = solution.y[0]
    chaotic_values = np.mod(chaotic_values * 1e6, 256).astype(int)
    return chaotic_values

def lorenz_chaos(t_max, dt, sigma=10.0, rho=28.0, beta=8.0 / 3.0):
    t = np.arange(0, t_max, dt)
    def equations(t, xyz):
        x, y, z = xyz
        dx = sigma * (y - x)
        dy = x * (rho - z) - y
        dz = x * y - beta * z
        return [dx, dy, dz]
    y0 = [0.1, 0.0, 0.0]
    solution = solve_ivp(equations, [0, t_max], y0, t_eval=t)
    chaotic_values = solution.y[0]
    chaotic_values = np.mod(chaotic_values * 1e6, 256).astype(int)
    return chaotic_values

def hybrid_keys(double_pendulum_keys, lorenz_keys):
    min_length = min(len(double_pendulum_keys), len(lorenz_keys))
    double_pendulum_keys = double_pendulum_keys[:min_length]
    lorenz_keys = lorenz_keys[:min_length]
    return (double_pendulum_keys + lorenz_keys) % 256

def encrypt_image(image, keys):
    encrypted_image = np.zeros_like(image, dtype=np.uint8)
    key_index = 0
    
    for i in range(image.shape[0]):
        for j in range(image.shape[1]):
            for k in range(3):
                encrypted_image[i, j, k] = (image[i, j, k] + keys[key_index]) % 256
                key_index = (key_index + 1) % len(keys)
    return encrypted_image

def decrypt_image(encrypted_image, keys):
    decrypted_image = np.zeros_like(encrypted_image, dtype=np.uint8)
    key_index = 0
    
    for i in range(encrypted_image.shape[0]):
        for j in range(encrypted_image.shape[1]):
            for k in range(3):
                decrypted_image[i, j, k] = (encrypted_image[i, j, k] - keys[key_index]) % 256
                key_index = (key_index + 1) % len(keys)
    return decrypted_image
