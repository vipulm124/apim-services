terraform {
  required_providers {
    azurerm = {
        source = "hashicorp/azurerm"
        version = "3.75.0"
    }
  }
}

provider "azurerm" {
  features {
    
  }
}

resource "azurerm_resource_group" "resource_group" {
    name = var.azurerm_resource_group
  
}