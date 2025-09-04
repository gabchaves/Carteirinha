# Sistema de Cadastro - Carteirinhas ARTIFIOS

## Overview

This is a complete registration system for artisans (craftspeople) that generates ID cards automatically. The system integrates with Airtable for data storage and provides features for user registration, ID card generation with photos and QR codes, and verification functionality. Built with Streamlit, it offers a web-based interface for collecting artisan information and generating professional-looking ID cards that can be downloaded as JPG files.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit-based web application providing a simple, form-driven interface
- **UI Components**: Single-page application with registration forms, image upload capabilities, and preview functionality
- **State Management**: Uses Streamlit's built-in caching and session state for managing application data
- **User Flow**: Linear registration process with form validation, preview generation, and download capabilities

### Backend Architecture
- **Application Structure**: Modular Python architecture with separated concerns
  - `streamlit_app.py`: Main application entry point and UI logic
  - `airtable_helper.py`: Database integration and CRUD operations
  - `utils.py`: Utility functions for image processing and ID card generation
- **Image Processing**: PIL (Python Imaging Library) for template-based ID card generation
- **QR Code Generation**: Custom QR code creation for verification functionality
- **Error Handling**: Graceful degradation with development mode when external services are unavailable

### Data Storage Solutions
- **Primary Database**: Airtable integration for storing registration records
- **Data Schema**: Structured records containing personal information, contact details, craft specializations, and photo attachments
- **File Storage**: Image attachments stored in Airtable with fallback to local temporary storage
- **Development Mode**: System operates without Airtable connection for testing and development

### Authentication and Authorization
- **Access Control**: Environment variable-based API key authentication for Airtable
- **Security Model**: No user authentication required for registration process
- **Verification System**: QR code-based verification linking to record IDs

## External Dependencies

### Third-Party Services
- **Airtable**: Primary database service for storing registration data and file attachments
- **Configuration**: Requires API key, base ID, and table name configuration

### Core Libraries
- **streamlit**: Web application framework and user interface
- **pyairtable**: Official Airtable Python SDK for database operations
- **pillow (PIL)**: Image processing library for ID card generation and photo manipulation
- **qrcode**: QR code generation for verification functionality
- **requests**: HTTP client for API communications
- **python-dotenv**: Environment variable management

### Asset Requirements
- **Template Files**: ID card background template (`template_card.png`)
- **Logo Assets**: Organization logo for branding (`logo.png`)
- **Font Resources**: System fonts or custom typography for text rendering on ID cards

### Development Dependencies
- **Python**: Requires Python 3.11 or higher
- **Environment Variables**: Configurable through `.env` file for API credentials and service endpoints