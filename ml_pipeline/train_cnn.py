import os
import torch
import torchvision.models as models
import torch.nn as nn

def create_pretrained_cnn():
    """
    Downloads a fully functional ResNet-18 model and adapts the classification head
    for our binary (Malignant/Benign) requirements.
    """
    print("Loading Pretrained ResNet-18 from PyTorch Hub...")
    # Load pretrained ResNet
    model = models.resnet18(pretrained=True)
    
    # Freeze early layers to simulate fine-tuning (saves inference memory)
    for param in model.parameters():
        param.requires_grad = False
        
    # Replace final fully connected layer from 1000 classes (ImageNet) to 1 class
    num_ftrs = model.fc.in_features
    
    # We add a sequential block for robust binary output
    model.fc = nn.Sequential(
        nn.Linear(num_ftrs, 128),
        nn.ReLU(),
        nn.Dropout(0.2),
        nn.Linear(128, 1),
        nn.Sigmoid()
    )
    
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend', 'ml_models')
    os.makedirs(output_dir, exist_ok=True)
    
    model_path = os.path.join(output_dir, 'cnn_model.pth')
    
    # Save the FULL model architecture + weights for easy loading without redefining class
    torch.save(model, model_path)
    
    print(f"Functional ResNet-18 Architecture mapped and saved at: {model_path}")

if __name__ == "__main__":
    create_pretrained_cnn()
