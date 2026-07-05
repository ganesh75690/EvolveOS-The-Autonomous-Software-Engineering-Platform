import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#07111d",
        paper: "#f6f2ea",
        amber: {
          50: "#fff7e7",
          100: "#ffebc2",
          200: "#ffd88a",
          300: "#ffc14d",
          400: "#ffad19"
        },
        teal: {
          300: "#55d6be",
          400: "#21b6a8",
          500: "#11867e"
        },
        slate: {
          950: "#050910"
        }
      },
      boxShadow: {
        panel: "0 24px 80px rgba(7, 17, 29, 0.18)",
        glow: "0 0 0 1px rgba(255, 255, 255, 0.08), 0 24px 60px rgba(17, 134, 126, 0.22)"
      },
      backgroundImage: {
        "mesh-radial": "radial-gradient(circle at top left, rgba(255, 193, 77, 0.34), transparent 30%), radial-gradient(circle at top right, rgba(85, 214, 190, 0.24), transparent 28%), linear-gradient(135deg, #07111d 0%, #0b1624 45%, #101f32 100%)"
      }
    }
  },
  plugins: []
};

export default config;
