import discord
from discord.ext import commands
from discord import app_commands
import asyncio
from datetime import datetime
import json
import os
from dotenv import load_dotenv
import random
from keep_alive import keep_alive
# Charger le token depuis le fichier .env

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# Configuration
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# Stockage simple (à remplacer par une vraie base de données en production)
commandes_data = {}
tickets_actifs = {}

# Emojis et couleurs
COULEUR_PRINCIPALE = 0x5865F2
COULEUR_SUCCES = 0x57F287
COULEUR_ERREUR = 0xED4245

@bot.event
async def on_ready():
    print(f"✅ Bot connecté en tant que {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"✅ {len(synced)} commandes slash synchronisées")
    except Exception as e:
        print(f"❌ Erreur de synchronisation: {e}")
    
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="vos projets web 🚀"
        )
    )

# Configuration automatique du serveur
@bot.tree.command(name="setup", description="Configure automatiquement le serveur")
@app_commands.checks.has_permissions(administrator=True)
async def setup(interaction: discord.Interaction):
    await interaction.response.defer()
    
    guild = interaction.guild
    
    # === CRÉATION DES RÔLES ===
    roles_config = {
        "👑 Fondateur": {"color": 0xFF0000, "permissions": discord.Permissions.all()},
        "⚙️ Administrateur": {"color": 0xFF6B6B, "permissions": discord.Permissions(administrator=True)},
        "💼 Manager": {"color": 0x4ECDC4, "permissions": discord.Permissions(
            manage_channels=True, manage_messages=True, kick_members=True, manage_roles=True
        )},
        "🎨 Développeur": {"color": 0x5865F2, "permissions": discord.Permissions(
            view_channel=True, send_messages=True, attach_files=True
        )},
        "🖌️ Designer": {"color": 0xF7B731, "permissions": discord.Permissions(
            view_channel=True, send_messages=True, attach_files=True
        )},
        "📞 Support": {"color": 0x95E1D3, "permissions": discord.Permissions(
            view_channel=True, send_messages=True, manage_messages=True
        )},
        "💎 VIP": {"color": 0xFFD700, "permissions": discord.Permissions(
            view_channel=True, send_messages=True, embed_links=True, attach_files=True
        )},
        "⭐ Client Premium": {"color": 0x9B59B6, "permissions": discord.Permissions(
            view_channel=True, send_messages=True
        )},
        "🛒 Client": {"color": 0x3498DB, "permissions": discord.Permissions(
            view_channel=True, send_messages=True
        )},
        "👤 Membre": {"color": 0x7F8C8D, "permissions": discord.Permissions(
            view_channel=True, read_messages=True
        )}
    }
    
    roles_created = {}
    for role_name, config in roles_config.items():
        try:
            role = await guild.create_role(
                name=role_name,
                color=discord.Color(config["color"]),
                permissions=config["permissions"],
                hoist=True,
                mentionable=True
            )
            roles_created[role_name] = role
            print(f"✅ Rôle créé: {role_name}")
        except Exception as e:
            print(f"❌ Erreur création rôle {role_name}: {e}")
    
    # Création des catégories
    categories = {
        "📋 INFORMATIONS": [],
        "🎫 TICKETS": [],
        "💼 COMMANDES": [],
        "📊 SUIVI": [],
        "👥 ÉQUIPE": [],
        "🎉 COMMUNAUTÉ": []
    }
    
    for cat_name in categories:
        category = await guild.create_category(cat_name)
        categories[cat_name] = category
    
    # Canaux d'information
    bienvenue = await guild.create_text_channel("👋┃bienvenue", category=categories["📋 INFORMATIONS"])
    tarifs = await guild.create_text_channel("💰┃tarifs", category=categories["📋 INFORMATIONS"])
    portfolio = await guild.create_text_channel("🎨┃portfolio", category=categories["📋 INFORMATIONS"])
    regles = await guild.create_text_channel("📜┃règles", category=categories["📋 INFORMATIONS"])
    
    # Canaux tickets
    tickets = await guild.create_text_channel("🎫┃créer-ticket", category=categories["🎫 TICKETS"])
    
    # Canaux commandes
    commandes_en_cours = await guild.create_text_channel("⏳┃en-cours", category=categories["💼 COMMANDES"])
    commandes_terminees = await guild.create_text_channel("✅┃terminées", category=categories["💼 COMMANDES"])
    
    # Canaux suivi
    logs = await guild.create_text_channel("📝┃logs", category=categories["📊 SUIVI"])
    avis = await guild.create_text_channel("⭐┃avis-clients", category=categories["📊 SUIVI"])
    statistiques = await guild.create_text_channel("📈┃statistiques", category=categories["📊 SUIVI"])
    
    # Canaux équipe (privés)
    equipe_chat = await guild.create_text_channel("💬┃équipe-chat", category=categories["👥 ÉQUIPE"])
    equipe_projets = await guild.create_text_channel("📁┃projets-en-cours", category=categories["👥 ÉQUIPE"])
    equipe_ressources = await guild.create_text_channel("📚┃ressources", category=categories["👥 ÉQUIPE"])
    
    # Permissions équipe (seulement staff)
    staff_roles = ["👑 Fondateur", "⚙️ Administrateur", "💼 Manager", "🎨 Développeur", "🖌️ Designer", "📞 Support"]
    for channel in [equipe_chat, equipe_projets, equipe_ressources]:
        await channel.set_permissions(guild.default_role, view_channel=False)
        for role_name in staff_roles:
            if role_name in roles_created:
                await channel.set_permissions(roles_created[role_name], view_channel=True, send_messages=True)
    
    # Canaux communauté
    general = await guild.create_text_channel("💬┃général", category=categories["🎉 COMMUNAUTÉ"])
    partenariats = await guild.create_text_channel("🤝┃partenariats", category=categories["🎉 COMMUNAUTÉ"])
    suggestions = await guild.create_text_channel("💡┃suggestions", category=categories["🎉 COMMUNAUTÉ"])
    
    # Salon vocal VIP
    salon_vip = await guild.create_voice_channel("🎤┃Salon VIP", category=categories["🎉 COMMUNAUTÉ"])
    await salon_vip.set_permissions(guild.default_role, view_channel=False)
    if "💎 VIP" in roles_created:
        await salon_vip.set_permissions(roles_created["💎 VIP"], view_channel=True, connect=True)
    
    # Message de bienvenue
    embed_bienvenue = discord.Embed(
        title="🎉 Bienvenue dans notre Studio Web !",
        description="Merci de rejoindre notre serveur de création de sites web sur mesure.\n\n"
                    "**Nos services :**\n"
                    "• Sites vitrine professionnels\n"
                    "• E-commerce personnalisés\n"
                    "• Applications web\n"
                    "• Design UI/UX moderne\n"
                    "• Responsive & optimisé SEO\n\n"
                    "**Comment commander ?**\n"
                    "1. Consultez nos tarifs dans <#" + str(tarifs.id) + ">\n"
                    "2. Créez un ticket dans <#" + str(tickets.id) + ">\n"
                    "3. Discutez de votre projet avec notre équipe",
        color=COULEUR_PRINCIPALE
    )
    embed_bienvenue.set_footer(text="Qualité • Rapidité • Créativité")
    await bienvenue.send(embed=embed_bienvenue)
    
    # Message de tarifs
    embed_tarifs = discord.Embed(
        title="💰 Nos Tarifs",
        description="Voici nos différentes offres adaptées à vos besoins :",
        color=COULEUR_PRINCIPALE
    )
    embed_tarifs.add_field(
        name="🌟 STARTER - 299€",
        value="• Site vitrine 1-3 pages\n• Design responsive\n• Formulaire de contact\n• Livraison 5-7 jours",
        inline=False
    )
    embed_tarifs.add_field(
        name="🚀 PROFESSIONNEL - 599€",
        value="• Site vitrine 5-8 pages\n• Design personnalisé\n• SEO optimisé\n• Animations modernes\n• Livraison 10-14 jours",
        inline=False
    )
    embed_tarifs.add_field(
        name="💎 PREMIUM - 1299€",
        value="• Site complexe illimité\n• E-commerce inclus\n• Panel admin\n• Maintenance 1 mois\n• Livraison 3-4 semaines",
        inline=False
    )
    embed_tarifs.add_field(
        name="⚡ SUR MESURE",
        value="Projet unique ? Contactez-nous pour un devis personnalisé !",
        inline=False
    )
    await tarifs.send(embed=embed_tarifs)
    
    # Panel de création de ticket
    view = TicketView()
    embed_ticket = discord.Embed(
        title="🎫 Système de Tickets",
        description="Cliquez sur le bouton ci-dessous pour créer un ticket et discuter de votre projet avec notre équipe !\n\n"
                    "**Temps de réponse moyen :** < 2 heures",
        color=COULEUR_PRINCIPALE
    )
    await tickets.send(embed=embed_ticket, view=view)
    
    # Message dans le salon général avec système de rôles auto
    auto_role_view = AutoRoleView(roles_created)
    embed_auto_roles = discord.Embed(
        title="🎭 Vérification - Devenir Membre",
        description="**Bienvenue sur notre serveur !**\n\n"
                    "Pour accéder à tous les salons et devenir membre vérifié, "
                    "clique sur le bouton ✅ ci-dessous.\n\n"
                    "Cela te donnera le rôle **👤 Membre** et l'accès complet au serveur.",
        color=COULEUR_PRINCIPALE
    )
    embed_auto_roles.set_footer(text="Clique sur ✅ pour te vérifier")
    verification_msg = await general.send(embed=embed_auto_roles, view=auto_role_view)
    
    # Épingler le message
    try:
        await verification_msg.pin()
    except:
        pass
    
    # Message de sélection de rôles optionnels
    role_view = RoleSelectionView(roles_created)
    embed_roles = discord.Embed(
        title="🎨 Rôles Optionnels",
        description="Personnalise ton profil en choisissant tes centres d'intérêt !\n\n"
                    "🛒 **Client** - Tu as commandé ou commande un site\n"
                    "🔔 **Notifications** - Reçois les annonces importantes\n"
                    "🎨 **Passionné Design** - Tu aimes le design et l'UI/UX\n"
                    "💻 **Passionné Code** - Tu aimes le développement web",
        color=COULEUR_PRINCIPALE
    )
    embed_roles.set_footer(text="Ces rôles sont optionnels et peuvent être changés à tout moment")
    await general.send(embed=embed_roles, view=role_view)
    
    await interaction.followup.send("✅ Serveur configuré avec succès avec tous les rôles et salons !", ephemeral=True)

# Système de tickets
class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label="Créer un ticket", style=discord.ButtonStyle.green, emoji="🎫", custom_id="create_ticket")
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        user = interaction.user
        
        # Vérifier si l'utilisateur a déjà un ticket
        if user.id in tickets_actifs:
            await interaction.response.send_message("❌ Vous avez déjà un ticket ouvert !", ephemeral=True)
            return
        
        # Créer le salon ticket
        category = discord.utils.get(guild.categories, name="🎫 TICKETS")
        ticket_channel = await guild.create_text_channel(
            f"ticket-{user.name}",
            category=category,
            topic=f"Ticket de {user.name} - {user.id}"
        )
        
        # Permissions
        await ticket_channel.set_permissions(guild.default_role, view_channel=False)
        await ticket_channel.set_permissions(user, view_channel=True, send_messages=True)
        await ticket_channel.set_permissions(guild.me, view_channel=True, send_messages=True)
        
        tickets_actifs[user.id] = ticket_channel.id
        
        # Message dans le ticket
        embed = discord.Embed(
            title=f"Ticket de {user.name}",
            description="Bienvenue ! Notre équipe va vous répondre très bientôt.\n\n"
                        "**En attendant, dites-nous :**\n"
                        "• Quel type de site souhaitez-vous ?\n"
                        "• Quelle est votre deadline ?\n"
                        "• Avez-vous un budget spécifique ?\n"
                        "• Des références de sites que vous aimez ?",
            color=COULEUR_PRINCIPALE,
            timestamp=datetime.now()
        )
        embed.set_footer(text="Cliquez sur 🔒 pour fermer le ticket")
        
        view = TicketControlView()
        await ticket_channel.send(f"{user.mention}", embed=embed, view=view)
        
        await interaction.response.send_message(f"✅ Ticket créé : {ticket_channel.mention}", ephemeral=True)

class TicketControlView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label="Fermer", style=discord.ButtonStyle.red, emoji="🔒", custom_id="close_ticket")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Trouver l'utilisateur du ticket
        user_id = None
        for uid, cid in tickets_actifs.items():
            if cid == interaction.channel.id:
                user_id = uid
                break
        
        if user_id:
            del tickets_actifs[user_id]
        
        embed = discord.Embed(
            title="🔒 Ticket fermé",
            description="Ce ticket sera supprimé dans 5 secondes...",
            color=COULEUR_ERREUR
        )
        await interaction.response.send_message(embed=embed)
        await asyncio.sleep(5)
        await interaction.channel.delete()

# Commande pour créer une commande
@bot.tree.command(name="commande", description="Créer une nouvelle commande client")
@app_commands.describe(
    client="Le client",
    package="Le package choisi",
    prix="Le prix en euros",
    deadline="Deadline (ex: 7j, 2sem)"
)
async def nouvelle_commande(
    interaction: discord.Interaction,
    client: discord.Member,
    package: str,
    prix: int,
    deadline: str
):
    commande_id = len(commandes_data) + 1
    
    commandes_data[commande_id] = {
        "client_id": client.id,
        "package": package,
        "prix": prix,
        "deadline": deadline,
        "status": "En cours",
        "date": datetime.now().isoformat()
    }
    
    embed = discord.Embed(
        title=f"📦 Nouvelle Commande #{commande_id}",
        color=COULEUR_SUCCES
    )
    embed.add_field(name="Client", value=client.mention, inline=True)
    embed.add_field(name="Package", value=package, inline=True)
    embed.add_field(name="Prix", value=f"{prix}€", inline=True)
    embed.add_field(name="Deadline", value=deadline, inline=True)
    embed.add_field(name="Status", value="⏳ En cours", inline=True)
    embed.set_footer(text=f"Commande #{commande_id}")
    embed.timestamp = datetime.now()
    
    await interaction.response.send_message(embed=embed)
    await client.send(f"✅ Votre commande #{commande_id} a été créée ! Nous commençons le travail immédiatement.")

# Commande pour marquer une commande comme terminée
@bot.tree.command(name="terminer", description="Marquer une commande comme terminée")
@app_commands.describe(commande_id="L'ID de la commande")
async def terminer_commande(interaction: discord.Interaction, commande_id: int):
    if commande_id not in commandes_data:
        await interaction.response.send_message("❌ Commande introuvable !", ephemeral=True)
        return
    
    commandes_data[commande_id]["status"] = "Terminée"
    client = interaction.guild.get_member(commandes_data[commande_id]["client_id"])
    
    embed = discord.Embed(
        title=f"✅ Commande #{commande_id} Terminée !",
        description=f"La commande de {client.mention} est terminée et prête à être livrée !",
        color=COULEUR_SUCCES
    )
    
    await interaction.response.send_message(embed=embed)
    
    # Demander un avis
    view = AvisView(commande_id)
    await client.send(
        f"🎉 Votre site est terminé ! Commande #{commande_id}\n"
        f"Nous aimerions avoir votre avis :",
        view=view
    )

class AvisView(discord.ui.View):
    def __init__(self, commande_id):
        super().__init__(timeout=None)
        self.commande_id = commande_id
    
    @discord.ui.button(label="⭐⭐⭐⭐⭐", style=discord.ButtonStyle.green, custom_id="avis_5")
    async def avis_5(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.enregistrer_avis(interaction, 5)
    
    @discord.ui.button(label="⭐⭐⭐⭐", style=discord.ButtonStyle.primary, custom_id="avis_4")
    async def avis_4(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.enregistrer_avis(interaction, 4)
    
    async def enregistrer_avis(self, interaction: discord.Interaction, note: int):
        await interaction.response.send_message(f"✅ Merci pour votre avis de {note}/5 étoiles !", ephemeral=True)

# Système d'auto-rôle "Membre"
class AutoRoleView(discord.ui.View):
    def __init__(self, roles):
        super().__init__(timeout=None)
        self.roles = roles
    
    @discord.ui.button(label="Devenir Membre", style=discord.ButtonStyle.success, emoji="✅", custom_id="auto_role_membre")
    async def devenir_membre(self, interaction: discord.Interaction, button: discord.ui.Button):
        role = discord.utils.get(interaction.guild.roles, name="👤 Membre")
        
        if not role:
            await interaction.response.send_message("❌ Rôle Membre introuvable!", ephemeral=True)
            return
        
        if role in interaction.user.roles:
            await interaction.response.send_message("✅ Tu es déjà membre vérifié!", ephemeral=True)
            return
        
        try:
            await interaction.user.add_roles(role)
            
            embed = discord.Embed(
                title="🎉 Bienvenue !",
                description=f"Félicitations {interaction.user.mention} !\n\n"
                            f"Tu as maintenant le rôle **{role.name}** et accès à tout le serveur.\n\n"
                            "**Prochaines étapes :**\n"
                            "• Consulte nos tarifs pour ton projet web\n"
                            "• Choisis tes rôles optionnels ci-dessous\n"
                            "• Crée un ticket pour nous parler de ton projet\n\n"
                            "Bonne visite ! 🚀",
                color=COULEUR_SUCCES
            )
            embed.set_thumbnail(url=interaction.user.display_avatar.url)
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
            # Log dans le salon logs
            logs_channel = discord.utils.get(interaction.guild.channels, name="📝┃logs")
            if logs_channel:
                log_embed = discord.Embed(
                    description=f"✅ {interaction.user.mention} s'est vérifié et a obtenu le rôle {role.mention}",
                    color=COULEUR_SUCCES,
                    timestamp=datetime.now()
                )
                await logs_channel.send(embed=log_embed)
                
        except Exception as e:
            await interaction.response.send_message(f"❌ Erreur lors de l'attribution du rôle: {e}", ephemeral=True)

# Système de sélection de rôles optionnels
class RoleSelectionView(discord.ui.View):
    def __init__(self, roles):
        super().__init__(timeout=None)
        self.roles = roles
    
    @discord.ui.button(label="Client", style=discord.ButtonStyle.primary, emoji="🛒", custom_id="role_client")
    async def role_client(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.toggle_role(interaction, "🛒 Client")
    
    @discord.ui.button(label="Notifications", style=discord.ButtonStyle.secondary, emoji="🔔", custom_id="role_notif")
    async def role_notif(self, interaction: discord.Interaction, button: discord.ui.Button):
        role = discord.utils.get(interaction.guild.roles, name="🔔 Notifications")
        if not role:
            role = await interaction.guild.create_role(
                name="🔔 Notifications",
                mentionable=True,
                color=discord.Color(0xE74C3C)
            )
        await self.toggle_role_object(interaction, role)
    
    @discord.ui.button(label="Passionné Design", style=discord.ButtonStyle.secondary, emoji="🎨", custom_id="role_design")
    async def role_design(self, interaction: discord.Interaction, button: discord.ui.Button):
        role = discord.utils.get(interaction.guild.roles, name="🎨 Passionné Design")
        if not role:
            role = await interaction.guild.create_role(
                name="🎨 Passionné Design",
                color=discord.Color(0xE91E63)
            )
        await self.toggle_role_object(interaction, role)
    
    @discord.ui.button(label="Passionné Code", style=discord.ButtonStyle.secondary, emoji="💻", custom_id="role_code")
    async def role_code(self, interaction: discord.Interaction, button: discord.ui.Button):
        role = discord.utils.get(interaction.guild.roles, name="💻 Passionné Code")
        if not role:
            role = await interaction.guild.create_role(
                name="💻 Passionné Code",
                color=discord.Color(0x2ECC71)
            )
        await self.toggle_role_object(interaction, role)
    
    async def toggle_role(self, interaction: discord.Interaction, role_name: str):
        if role_name in self.roles:
            role = self.roles[role_name]
        else:
            role = discord.utils.get(interaction.guild.roles, name=role_name)
        
        await self.toggle_role_object(interaction, role)
    
    async def toggle_role_object(self, interaction: discord.Interaction, role):
        if not role:
            await interaction.response.send_message("❌ Rôle non trouvé!", ephemeral=True)
            return
        
        if role in interaction.user.roles:
            await interaction.user.remove_roles(role)
            await interaction.response.send_message(f"➖ Rôle **{role.name}** retiré!", ephemeral=True)
        else:
            await interaction.user.add_roles(role)
            await interaction.response.send_message(f"✅ Rôle **{role.name}** ajouté!", ephemeral=True)

# Commande pour attribuer un rôle
@bot.tree.command(name="role", description="Attribuer un rôle à un membre")
@app_commands.describe(
    membre="Le membre",
    role="Le nom du rôle"
)
@app_commands.checks.has_permissions(manage_roles=True)
async def attribuer_role(interaction: discord.Interaction, membre: discord.Member, role: discord.Role):
    if role in membre.roles:
        await membre.remove_roles(role)
        await interaction.response.send_message(f"✅ Rôle {role.mention} retiré de {membre.mention}")
    else:
        await membre.add_roles(role)
        await interaction.response.send_message(f"✅ Rôle {role.mention} attribué à {membre.mention}")

@bot.tree.command(name="clear", description="Supprime un certain nombre de messages")
@app_commands.describe(nombre="Nombre de messages à supprimer")
@app_commands.checks.has_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, nombre: int):
    if nombre < 1:
        await interaction.response.send_message("❌ Le nombre doit être supérieur à 0", ephemeral=True)
        return
    
    await interaction.channel.purge(limit=nombre)
    await interaction.response.send_message(f"🧹 {nombre} messages supprimés !", ephemeral=True)

@bot.tree.command(name="ping", description="Affiche la latence du bot")
async def ping(interaction: discord.Interaction):
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f"🏓 Pong ! Latence : `{latency}ms`")

@bot.tree.command(name="serveurinfo", description="Affiche les informations du serveur")
async def serveurinfo(interaction: discord.Interaction):
    guild = interaction.guild
    embed = discord.Embed(title=f"📊 Informations du serveur {guild.name}", color=COULEUR_PRINCIPALE)
    embed.add_field(name="👑 Propriétaire", value=guild.owner.mention, inline=True)
    embed.add_field(name="👥 Membres", value=len(guild.members), inline=True)
    embed.add_field(name="📆 Créé le", value=guild.created_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="📂 Salons", value=len(guild.channels), inline=True)
    embed.set_thumbnail(url=guild.icon.url if guild.icon else None)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="facture", description="Génère une facture simple pour une commande")
@app_commands.describe(commande_id="L'ID de la commande")
async def facture(interaction: discord.Interaction, commande_id: int):
    if commande_id not in commandes_data:
        await interaction.response.send_message("❌ Commande introuvable !", ephemeral=True)
        return

    data = commandes_data[commande_id]
    client = interaction.guild.get_member(data["client_id"])

    embed = discord.Embed(
        title=f"🧾 Facture Commande #{commande_id}",
        description="Merci pour votre confiance ! Voici le récapitulatif de votre commande :",
        color=COULEUR_PRINCIPALE
    )
    embed.add_field(name="Client", value=client.mention if client else "Inconnu", inline=True)
    embed.add_field(name="Package", value=data["package"], inline=True)
    embed.add_field(name="Prix", value=f"{data['prix']}€", inline=True)
    embed.add_field(name="Deadline", value=data["deadline"], inline=True)
    embed.add_field(name="Date", value=data["date"][:10], inline=True)
    embed.add_field(name="Status", value=data["status"], inline=True)
    embed.set_footer(text="Studio Web - Facture générée automatiquement")
    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="stats", description="Affiche les statistiques du serveur et du bot")
async def stats(interaction: discord.Interaction):
    total_commandes = len(commandes_data)
    en_cours = sum(1 for c in commandes_data.values() if c["status"] == "En cours")
    terminees = total_commandes - en_cours
    
    embed = discord.Embed(
        title="📊 Statistiques du Studio",
        color=COULEUR_PRINCIPALE
    )
    embed.add_field(name="Commandes totales", value=total_commandes, inline=True)
    embed.add_field(name="En cours", value=en_cours, inline=True)
    embed.add_field(name="Terminées", value=terminees, inline=True)
    embed.add_field(name="Tickets actifs", value=len(tickets_actifs), inline=True)
    embed.add_field(name="Membres", value=len(interaction.guild.members), inline=True)
    embed.timestamp = datetime.now()
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="restart", description="Redémarre le bot (admin uniquement)")
@app_commands.checks.has_permissions(administrator=True)
async def restart(interaction: discord.Interaction):
    await interaction.response.send_message("🔄 Redémarrage du bot...", ephemeral=True)
    await bot.close()

@bot.tree.command(name="userinfo", description="Affiche les informations d'un membre")
@app_commands.describe(membre="Le membre à inspecter")
async def userinfo(interaction: discord.Interaction, membre: discord.Member):
    embed = discord.Embed(
        title=f"👤 Informations sur {membre.display_name}",
        color=membre.color if membre.color.value else COULEUR_PRINCIPALE
    )
    embed.add_field(name="🆔 ID", value=membre.id, inline=True)
    embed.add_field(name="📅 Compte créé", value=membre.created_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="📅 A rejoint", value=membre.joined_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="🎭 Rôles", value=", ".join([r.name for r in membre.roles if r.name != "@everyone"]), inline=False)
    embed.set_thumbnail(url=membre.display_avatar.url)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="giveaway", description="Créer un giveaway simple")
@app_commands.describe(recompense="Nom du lot", duree="Durée en secondes")
@app_commands.checks.has_permissions(manage_messages=True)
async def giveaway(interaction: discord.Interaction, recompense: str, duree: int):
    embed = discord.Embed(
        title="🎉 Giveaway !",
        description=f"**Prix :** {recompense}\nRéagis avec 🎉 pour participer !",
        color=COULEUR_PRINCIPALE
    )
    msg = await interaction.channel.send(embed=embed)
    await msg.add_reaction("🎉")
    await interaction.response.send_message("✅ Giveaway lancé !", ephemeral=True)

    await asyncio.sleep(duree)
    msg = await interaction.channel.fetch_message(msg.id)
    participants = [u for u in await msg.reactions[0].users().flatten() if not u.bot]

    if not participants:
        await interaction.channel.send("❌ Personne n’a participé au giveaway.")
        return

    gagnant = random.choice(participants)
    await interaction.channel.send(f"🎊 Félicitations {gagnant.mention} ! Tu gagnes **{recompense}** !")


# Commande pour promouvoir un membre dans l'équipe
@bot.tree.command(name="recruter", description="Recruter un membre dans l'équipe")
@app_commands.describe(
    membre="Le membre à recruter",
    poste="Le poste (développeur, designer, support)"
)
@app_commands.checks.has_permissions(administrator=True)
async def recruter(interaction: discord.Interaction, membre: discord.Member, poste: str):
    postes_roles = {
        "développeur": "🎨 Développeur",
        "designer": "🖌️ Designer",
        "support": "📞 Support",
        "manager": "💼 Manager"
    }
    
    role_name = postes_roles.get(poste.lower())
    if not role_name:
        await interaction.response.send_message("❌ Poste invalide! Choisis: développeur, designer, support, manager", ephemeral=True)
        return
    
    role = discord.utils.get(interaction.guild.roles, name=role_name)
    if not role:
        await interaction.response.send_message("❌ Rôle non trouvé!", ephemeral=True)
        return
    
    await membre.add_roles(role)
    
    embed = discord.Embed(
        title="🎉 Nouveau Membre de l'Équipe !",
        description=f"Bienvenue à {membre.mention} dans l'équipe en tant que **{role_name}** !",
        color=COULEUR_SUCCES
    )
    await interaction.response.send_message(embed=embed)
    data = await self.http.static_login(TOKEN)

    # Message privé au nouveau membre
    try:
        welcome_embed = discord.Embed(
            title="🎊 Bienvenue dans l'équipe !",
            description=f"Félicitations ! Tu as été recruté en tant que **{role_name}**.\n\n"
                        f"Tu as maintenant accès aux salons de l'équipe. N'hésite pas à poser des questions !",
            color=COULEUR_SUCCES
        )
        await membre.send(embed=welcome_embed)
    except:
        pass

# Commande d'information
@bot.tree.command(name="info", description="Informations sur le bot")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(
        title="ℹ️ Bot de Gestion - Studio Web",
        description="Bot professionnel pour gérer un service de création de sites web",
        color=COULEUR_PRINCIPALE
    )
    embed.add_field(name="Commandes", value=f"{len(bot.tree.get_commands())} commandes", inline=True)
    embed.add_field(name="Tickets actifs", value=f"{len(tickets_actifs)}", inline=True)
    embed.add_field(name="Commandes", value=f"{len(commandes_data)}", inline=True)
    
    await interaction.response.send_message(embed=embed)

# Événement de bienvenue pour nouveau membre
@bot.event
async def on_member_join(member):
    # Attribuer le rôle "Membre" automatiquement
    role = discord.utils.get(member.guild.roles, name="👤 Membre")
    if role:
        await member.add_roles(role)
    
    # Message de bienvenue en MP
    embed = discord.Embed(
        title=f"👋 Bienvenue {member.name} !",
        description=f"Merci d'avoir rejoint **{member.guild.name}** !\n\n"
                    "🎯 Nous créons des sites web sur mesure\n"
                    "💬 N'hésite pas à créer un ticket pour discuter de ton projet\n"
                    "🎭 Va dans le salon général pour choisir tes rôles",
        color=COULEUR_PRINCIPALE
    )
    embed.set_thumbnail(url=member.guild.icon.url if member.guild.icon else None)
    
    try:
        await member.send(embed=embed)
    except:
        pass
    
    # Message dans un salon de logs si existant
    logs_channel = discord.utils.get(member.guild.channels, name="📝┃logs")
    if logs_channel:
        log_embed = discord.Embed(
            description=f"👋 {member.mention} a rejoint le serveur",
            color=COULEUR_SUCCES,
            timestamp=datetime.now()
        )
        log_embed.set_footer(text=f"ID: {member.id}")
        await logs_channel.send(embed=log_embed)

# Commande pour envoyer une annonce
@bot.tree.command(name="annonce", description="Envoyer une annonce")
@app_commands.describe(
    titre="Titre de l'annonce",
    message="Contenu de l'annonce",
    mentionner="Mentionner @everyone ou un rôle"
)
@app_commands.checks.has_permissions(administrator=True)
async def annonce(interaction: discord.Interaction, titre: str, message: str, mentionner: str = None):
    embed = discord.Embed(
        title=f"📢 {titre}",
        description=message,
        color=COULEUR_PRINCIPALE,
        timestamp=datetime.now()
    )
    embed.set_footer(text=f"Annonce par {interaction.user.name}")
    
    mention_text = ""
    if mentionner:
        if mentionner.lower() == "everyone":
            mention_text = "@everyone"
        else:
            role = discord.utils.get(interaction.guild.roles, name=mentionner)
            if role:
                mention_text = role.mention
    
    await interaction.response.send_message("✅ Annonce envoyée!", ephemeral=True)
    await interaction.channel.send(content=mention_text, embed=embed)

keep_alive()

if __name__ == "__main__":
    print("🚀 Démarrage du bot...")
    bot.run(TOKEN)