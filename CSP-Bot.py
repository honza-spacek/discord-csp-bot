import discord
from discord.ext import commands
import traceback
import os

# ----------------------------------------------------
# KONFIGURACE 
# ----------------------------------------------------
TOKEN = os.getenv("DISCORD_TOKEN")

CHANNEL_ID = 1397339175908544563

ROLE_EMPLOYEE = 1302043111563722826      # zaměstnanec (C – zelená)
ROLE_CLIENT = 1302041372542636032        # klient (D – modrá)
ROLE_FRIEND = 1302044993103331388        # host / přítel (E – oranžová)

ROLE_LABELS = {
    ROLE_EMPLOYEE: "VEDOUCÍ / KLÍČOVÝ PRACOVNÍK",
    ROLE_CLIENT: "ZAMĚSTNANEC / KLIENT",
    ROLE_FRIEND: "HOST / PŘÍTEL CSP",
}


GREEN = discord.ButtonStyle.success
BLUE = discord.ButtonStyle.primary
ORANGE = discord.ButtonStyle.danger

# ----------------------------------------------------
# BOT
# ----------------------------------------------------
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ----------------------------------------------------
# TLAČÍTKA
# ----------------------------------------------------
class RoleSelectView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="C – VEDOUCÍ / KLÍČOVÝ PR.", style=GREEN, custom_id="role_employee")
    async def employee_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await handle_role_selection(interaction, ROLE_EMPLOYEE)

    @discord.ui.button(label="D – ZAMĚSTNANEC / KLIENT", style=BLUE, custom_id="role_client")
    async def client_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await handle_role_selection(interaction, ROLE_CLIENT)

    @discord.ui.button(label="E – HOST / PŘÍTEL CSP", style=ORANGE, custom_id="role_friend")
    async def friend_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await handle_role_selection(interaction, ROLE_FRIEND)

# ----------------------------------------------------
# FUNKCE PRO PŘIŘAZENÍ ROLE (DEBUG VERZE)
# ----------------------------------------------------
async def handle_role_selection(interaction: discord.Interaction, selected_role_id: int):

    print("\n--- NOVÝ POKUS O PŘIŘAZENÍ ROLE ---")

    try:
        guild = interaction.guild
        user = interaction.user

        print(f"Uživatel: {user} ({user.id})")
        print(f"Server: {guild.name if guild else 'None'}")
        print(f"Vybraná role ID: {selected_role_id}")

        if guild is None:
            raise Exception("interaction.guild je None")

        selected_role = guild.get_role(selected_role_id)
        if selected_role is None:
            raise Exception(f"Role s ID {selected_role_id} nebyla nalezena")

        print(f"Vybraná role: {selected_role.name}")

        all_roles = [ROLE_EMPLOYEE, ROLE_CLIENT, ROLE_FRIEND]

        # odebrání ostatních rolí
        for role_id in all_roles:
            role = guild.get_role(role_id)
            if role and role in user.roles and role_id != selected_role_id:
                print(f"Odebírám roli: {role.name}")
                await user.remove_roles(role)

        # přidání nové role
        if selected_role not in user.roles:
            print(f"Přidávám roli: {selected_role.name}")
            await user.add_roles(selected_role)
        else:
            print("Uživatel už tuto roli má")

        official_label = ROLE_LABELS.get(selected_role_id, "neznámá role")

        await interaction.response.send_message(
            f"✔️ Role **{official_label}** byla úspěšně nastavena.",
            ephemeral=True
        )

        print("✔️ Operace dokončena bez chyby")

    except Exception as e:
        print("❌ CHYBA PŘI PŘIŘAZENÍ ROLE")
        traceback.print_exc()

        if not interaction.response.is_done():
            await interaction.response.send_message(
                "❌ Role se nepodařila přiřadit. Kontaktuj administrátora.",
                ephemeral=True
            )

# ----------------------------------------------------
# ODESLÁNÍ EMBEDU + TLAČÍTEK
# ----------------------------------------------------
@bot.command()
@commands.has_permissions(administrator=True)
async def odeslatrole(ctx):

    embed = discord.Embed(
        title="Vyber si svou roli:",
        description="Vyber jednu z dostupných rolí kliknutím na tlačítko níže.",
        color=0x2F3136
    )

    channel = bot.get_channel(CHANNEL_ID)
    await channel.send(embed=embed, view=RoleSelectView())

    await ctx.send("Embed s tlačítky byl odeslán.")

# ----------------------------------------------------
# READY EVENT
# ----------------------------------------------------
@bot.event
async def on_ready():
    print(f"CSP-Bot je online jako {bot.user}")

    # registrace persistentních tlačítek
    bot.add_view(RoleSelectView())
    print("✔️ Persistentní RoleSelectView zaregistrována")

    try:
        synced = await bot.tree.sync()
        print(f"Slash příkazy synchronizovány: {synced}")
    except Exception as e:
        print(e)

# ----------------------------------------------------
# START BOT
# ----------------------------------------------------
bot.run(TOKEN)
