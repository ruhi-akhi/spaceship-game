import os
import shutil
import zipapp

def compile_game_zipapp():
    print("--- 🚀 Native Zero-Dependency Zipapp Compiler Run ---")
    
    workspace = os.getcwd()
    build_dir = os.path.join(workspace, "game_build_temp")
    output_exe = os.path.join(workspace, "game.pyz")
    
    # Clean previous temporary builds if any
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir)
        
    os.makedirs(build_dir, exist_ok=True)
    
    print("[+] Copying core application script...")
    # Copying game.py as the main entry point root
    shutil.copy("game.py", os.path.join(build_dir, "__main__.py"))
    
    # Dynamically bundling extracted local pygame package assets
    local_pygame = os.path.join(workspace, "pygame")
    if os.path.exists(local_pygame):
        print("[+] Embedding native local pygame build module...")
        shutil.copytree(local_pygame, os.path.join(build_dir, "pygame"), dirs_exist_ok=True)
        
    # Dynamically bundling assets folders like images
    local_img = os.path.join(workspace, "img")
    if os.path.exists(local_img):
        print("[+] Packing visual asset assets framework...")
        shutil.copytree(local_img, os.path.join(build_dir, "img"), dirs_exist_ok=True)

    print("[⚡] Packaging executable standalone runtime module...")
    # Compiling everything into a single standalone dynamic binary executable archive
    zipapp.create_archive(build_dir, target=output_exe, interpreter="/usr/bin/env python3")
    
    # Cleanup temp directory
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir)
        
    print(f"\n🎉 BOOM! SUCCESS! Your standalone app is ready: {output_exe}")
    print("💡 Now you can directly double-click 'game.pyz' inside your folder to play!")

if __name__ == "__main__":
    compile_game_zipapp()